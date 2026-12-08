"""Game engine. Owns all progress state: XP, levels, unlocks, mastery, spaced repetition.

The LLM never writes to this state; it only narrates and tutors.
All functions take an explicit `today` (datetime.date) so the logic is testable.
"""
from __future__ import annotations

import json
import math
import os
import tempfile
from datetime import date, timedelta

from curriculum import PATTERNS, PATTERN_BY_ID, PROBLEMS, PROBLEM_BY_ID
from lessons import BOOTCAMP, LESSONS, region_lessons, required_lessons

BASE_XP = {"E": 10, "M": 25, "H": 50}
HINT_PENALTY = 0.30          # -30% of base XP per hint
COMPLEXITY_BONUS = 5
REVIEW_XP = 8
INTERVALS = [1, 3, 7, 14, 30]  # days between reviews of a pattern
CLEAR_SOLVES = 3              # accepted problems needed to clear a pattern (unlocks neighbors)
MAX_REVIEWS_PER_DAY = 5
LESSON_XP = 10                # finishing a region's Training for the first time
LESSON_XP_PER_CORRECT = 2     # + per quiz question answered right on the first try
PROLOGUE = "prologue"         # Big-O lesson required before the very first quest
DIFF_RANK = {"E": 0, "M": 1, "H": 2}


# ---------- persistence ----------

def new_state() -> dict:
    return {
        "version": 1,
        "player": {"name": None, "xp": 0, "streak": 0, "last_active": None, "pos": "arrays"},
        "problems": {},   # str(problem_id) -> progress
        "patterns": {},   # pattern_id -> review schedule
        "log": [],
        "reviews_today": {"date": None, "count": 0},
        "lessons": {},    # lesson_id -> {"done": iso date, "best": correct, "total": n}
    }


def load(path: str) -> dict:
    if not os.path.exists(path):
        return new_state()
    with open(path) as f:
        return json.load(f)


def save(state: dict, path: str) -> None:
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(state, f, indent=1)
    os.replace(tmp, path)  # atomic: a crash never leaves a half-written save


# ---------- helpers ----------

def _d(s):
    return date.fromisoformat(s) if s else None


def level_for(xp: int) -> int:
    return int(math.floor(math.sqrt(xp / 50))) + 1


def xp_for_level(lvl: int) -> int:
    return 50 * (lvl - 1) ** 2


def _prob(state, pid) -> dict:
    return state["problems"].setdefault(str(pid), {
        "solves": 0, "best_hints": None, "hints": 0, "attempts": 0,
        "revealed": False, "resolve_due": None, "first_solved": None,
    })


def _pat(state, pat_id) -> dict:
    return state["patterns"].setdefault(pat_id, {
        "sr_idx": None, "due": None, "first_solve": None,
        "review_passed_7d": False, "boss_defeated": False,
    })


def _log(state, today, kind, **kw):
    state["log"].append({"date": today.isoformat(), "type": kind, **kw})
    state["log"] = state["log"][-300:]


def _touch_streak(state, today):
    p = state["player"]
    last = _d(p["last_active"])
    if last == today:
        return
    p["streak"] = p["streak"] + 1 if last == today - timedelta(days=1) else 1
    p["last_active"] = today.isoformat()


def _problems_of(pat_id):
    return [p for p in PROBLEMS if p["pattern"] == pat_id]


# ---------- lessons & roadmap order ----------

def lesson_done(state, lesson_id) -> bool:
    return lesson_id in state.get("lessons", {})


def lesson_needed(state, pid):
    """The first unfinished lesson quest `pid` requires (prologue, region basics, then advanced techniques), or None."""
    req = required_lessons(pid)
    if state["player"].get("track") == "beginner":   # never coded: the Python Bootcamp comes first
        req = BOOTCAMP + req
    return next((lid for lid in req if not lesson_done(state, lid)), None)


def quest_lock(state, pid):
    """Why a quest can't be started yet: None (open), "lesson" or "order".

    Quests follow the NeetCode roadmap order inside each region: a quest opens once every earlier
    non-premium quest there is solved (or revealed and waiting for its re-solve). Premium problems
    never block the road. Before any quest, the player trains: the Big-O prologue, the region's lesson, and any
    advanced-technique lesson placed before that quest.
    Already-solved quests are never locked (saves from before lessons existed keep working).
    """
    prob = PROBLEM_BY_ID[pid]
    if state["problems"].get(str(pid), {}).get("solves", 0):
        return None
    if lesson_needed(state, pid):
        return "lesson"
    for q in _problems_of(prob["pattern"]):
        if q["id"] == pid:
            return None
        pr = state["problems"].get(str(q["id"]), {})
        if not q["premium"] and not pr.get("solves") and not pr.get("revealed"):
            return "order"
    return None


def complete_lesson(state, lesson_id, today, correct: int, total: int) -> dict:
    old_level = level_for(state["player"]["xp"])
    before = _snapshot(state)
    lessons = state.setdefault("lessons", {})
    correct = max(0, min(int(correct), int(total)))
    first = lesson_id not in lessons
    xp = LESSON_XP + LESSON_XP_PER_CORRECT * correct if first else 0
    prev = lessons.get(lesson_id, {})
    lessons[lesson_id] = {"done": prev.get("done", today.isoformat()),
                          "best": max(prev.get("best", 0), correct), "total": int(total)}
    state["player"]["xp"] += xp
    if xp:
        _touch_streak(state, today)
        _log(state, today, "lesson", lesson=lesson_id, xp=xp)
    return {"xp": xp, "first": first, "events": _diff_events(before, _snapshot(state)),
            "level": level_for(state["player"]["xp"]), "old_level": old_level}


# ---------- derived status ----------

def pattern_status(state, pat_id) -> dict:
    probs = _problems_of(pat_id)
    solved = [p for p in probs if state["problems"].get(str(p["id"]), {}).get("solves", 0) > 0]
    clean = [p for p in solved if (state["problems"][str(p["id"])]["best_hints"] or 0) <= 1]
    cleared = len(solved) >= min(CLEAR_SOLVES, len(probs))
    sched = state["patterns"].get(pat_id, {})
    mastered = (
        len(clean) >= min(CLEAR_SOLVES, len(probs))
        and any(DIFF_RANK[p["diff"]] >= 1 for p in clean)
        and sched.get("review_passed_7d", False)
    )
    return {
        "solved": len(solved), "total": len(probs), "clean": len(clean),
        "cleared": cleared, "mastered": mastered,
        "due": sched.get("due"), "sr_idx": sched.get("sr_idx"),
        "boss_defeated": sched.get("boss_defeated", False),
        "review_passed_7d": sched.get("review_passed_7d", False),
    }


def is_unlocked(state, pat_id, _cache=None) -> bool:
    pat = PATTERN_BY_ID[pat_id]
    return all(pattern_status(state, pre)["cleared"] for pre in pat["prereqs"])


def reviews_due(state, today) -> list[str]:
    out = []
    for pat_id, s in state["patterns"].items():
        due = _d(s.get("due"))
        if due and due <= today:
            out.append(pat_id)
    out.sort(key=lambda pid: state["patterns"][pid]["due"])
    rt = state.get("reviews_today", {})
    done = rt.get("count", 0) if rt.get("date") == today.isoformat() else 0
    return out[: max(0, MAX_REVIEWS_PER_DAY - done)]


def boss_problem(state, pat_id):
    probs = sorted(_problems_of(pat_id), key=lambda p: -DIFF_RANK[p["diff"]])
    unsolved = [p for p in probs if state["problems"].get(str(p["id"]), {}).get("solves", 0) == 0]
    return (unsolved or probs)[0]


def _snapshot(state):
    return {pid: (is_unlocked(state, pid), pattern_status(state, pid)) for pid in PATTERN_BY_ID}


def _diff_events(before, after):
    ev = []
    for pid, (unl_b, st_b) in before.items():
        unl_a, st_a = after[pid]
        if unl_a and not unl_b:
            ev.append({"type": "unlocked", "pattern": pid})
        if st_a["cleared"] and not st_b["cleared"]:
            ev.append({"type": "cleared", "pattern": pid})
        if st_a["mastered"] and not st_b["mastered"]:
            ev.append({"type": "mastered", "pattern": pid})
    return ev


# ---------- actions ----------

def set_track(state, track: str):
    """beginner = never coded (the Python Bootcamp becomes required); coder = knows Python basics."""
    if track not in ("beginner", "coder"):
        raise ValueError("Unknown track.")
    state["player"]["track"] = track


def set_name(state, name: str):
    state["player"]["name"] = name.strip()[:20] or "Pythonista"


def travel(state, pat_id):
    if pat_id not in PATTERN_BY_ID:
        raise ValueError("unknown location")
    if not is_unlocked(state, pat_id):
        raise ValueError("That region is still sealed.")
    state["player"]["pos"] = pat_id


def use_hint(state, pid, boss=False) -> int:
    if boss:
        raise ValueError("No hints during a Guardian battle.")
    pr = _prob(state, pid)
    if pr["hints"] >= 3:
        return 3
    pr["hints"] += 1
    return pr["hints"]


def reveal(state, pid, today):
    pr = _prob(state, pid)
    if pr["hints"] < 3:
        raise ValueError("Use all three hints before the Oracle reveals a solution.")
    pr["revealed"] = True
    pr["resolve_due"] = (today + timedelta(days=1)).isoformat()
    _log(state, today, "reveal", problem=pid)


def record_fail(state, pid, today):
    pr = _prob(state, pid)
    pr["attempts"] += 1
    _log(state, today, "fail", problem=pid)


def record_accept(state, pid, today, complexity_ok=False, boss=False) -> dict:
    prob = PROBLEM_BY_ID[pid]
    pr = _prob(state, pid)
    before = _snapshot(state)
    old_level = level_for(state["player"]["xp"])

    # Solved right after peeking at the solution: doesn't count yet.
    if pr["revealed"] and today < _d(pr["resolve_due"]):
        return {"xp": 0, "counted": False,
                "message": "You studied the Oracle's solution today. Come back tomorrow and re-solve it from a blank editor to claim the XP.",
                "events": [], "level": old_level, "old_level": old_level}

    base = BASE_XP[prob["diff"]]
    hints = 0 if boss else pr["hints"]
    mult = max(0.1, 1 - HINT_PENALTY * hints)
    notes = []
    if pr["revealed"]:
        mult *= 0.5
        notes.append("re-solve after reveal x0.5")
    if pr["solves"] > 0 and not boss:
        mult *= 0.25
        notes.append("repeat solve x0.25")
    if boss:
        mult *= 2
        notes.append("Guardian x2")
    if hints:
        notes.append(f"{hints} hint{'s' if hints > 1 else ''} -{int(HINT_PENALTY * 100 * hints)}%")
    xp = int(round(base * mult))
    if complexity_ok:
        xp += COMPLEXITY_BONUS
        notes.append(f"+{COMPLEXITY_BONUS} complexity")
    xp = max(xp, 1)

    pr["solves"] += 1
    pr["best_hints"] = hints if pr["best_hints"] is None else min(pr["best_hints"], hints)
    pr["hints"] = 0
    pr["revealed"] = False
    pr["resolve_due"] = None
    pr["first_solved"] = pr["first_solved"] or today.isoformat()
    # The code review can arrive after the reward; it may add the complexity bonus once, same day.
    pr["bonus_pending"] = None if complexity_ok else today.isoformat()

    sched = _pat(state, prob["pattern"])
    if sched["first_solve"] is None:
        sched["first_solve"] = today.isoformat()
        sched["sr_idx"] = 0
        sched["due"] = (today + timedelta(days=INTERVALS[0])).isoformat()
    if boss:
        sched["boss_defeated"] = True

    state["player"]["xp"] += xp
    _touch_streak(state, today)
    _log(state, today, "accept", problem=pid, xp=xp, hints=hints, boss=boss)

    events = _diff_events(before, _snapshot(state))
    if boss:
        events.append({"type": "boss", "pattern": prob["pattern"]})
    new_level = level_for(state["player"]["xp"])
    return {"xp": xp, "counted": True, "notes": notes, "events": events,
            "level": new_level, "old_level": old_level}


def award_complexity_bonus(state, pid, today) -> dict:
    """Late +5 XP from an async code review. Only once, only for today's counted solve."""
    pr = _prob(state, pid)
    old_level = level_for(state["player"]["xp"])
    if pr.get("bonus_pending") != today.isoformat():
        return {"xp": 0, "level": old_level, "old_level": old_level, "events": []}
    pr["bonus_pending"] = None
    state["player"]["xp"] += COMPLEXITY_BONUS
    _log(state, today, "bonus", problem=pid, xp=COMPLEXITY_BONUS)
    return {"xp": COMPLEXITY_BONUS, "level": level_for(state["player"]["xp"]), "old_level": old_level, "events": []}


def record_review(state, pat_id, passed: bool, today) -> dict:
    sched = _pat(state, pat_id)
    before = _snapshot(state)
    old_level = level_for(state["player"]["xp"])
    was_due = _d(sched["due"]) is not None and _d(sched["due"]) <= today
    xp = 0
    if was_due:
        rt = state.setdefault("reviews_today", {"date": None, "count": 0})
        if rt.get("date") != today.isoformat():
            rt["date"], rt["count"] = today.isoformat(), 0
        rt["count"] += 1
        if passed:
            idx = min((sched["sr_idx"] or 0) + 1, len(INTERVALS) - 1)
            sched["sr_idx"] = idx
            sched["due"] = (today + timedelta(days=INTERVALS[idx])).isoformat()
            first = _d(sched["first_solve"])
            if first and (today - first).days >= 7:
                sched["review_passed_7d"] = True
            xp = REVIEW_XP
        else:
            sched["sr_idx"] = 0
            sched["due"] = (today + timedelta(days=INTERVALS[0])).isoformat()
    else:
        xp = 2 if passed else 0  # practice round
    state["player"]["xp"] += xp
    if xp:
        _touch_streak(state, today)
    _log(state, today, "review", pattern=pat_id, passed=passed, scheduled=was_due)
    return {"xp": xp, "scheduled": was_due, "next_due": sched["due"],
            "events": _diff_events(before, _snapshot(state)),
            "level": level_for(state["player"]["xp"]), "old_level": old_level}


# ---------- view ----------

def view(state, today) -> dict:
    xp = state["player"]["xp"]
    lvl = level_for(xp)
    pats = []
    for p in PATTERNS:
        st = pattern_status(state, p["id"])
        pats.append({
            "id": p["id"], "name": p["name"], "place": p["place"], "pos": p["pos"],
            "prereqs": p["prereqs"], "building": p["building"], "lore": p["lore"],
            "tells": p["tells"], "spells": p["spells"],
            "unlocked": is_unlocked(state, p["id"]), **st,
            "boss": boss_problem(state, p["id"])["id"], "lesson_ids": region_lessons(p["id"]),
        })
    probs = []
    for p in PROBLEMS:
        pr = state["problems"].get(str(p["id"]), {})
        probs.append({**p, "solves": pr.get("solves", 0), "hints": pr.get("hints", 0),
                      "best_hints": pr.get("best_hints"), "revealed": pr.get("revealed", False),
                      "resolve_due": pr.get("resolve_due"), "lock": quest_lock(state, p["id"]),
                      "need": lesson_needed(state, p["id"])})
    p = state["player"]
    streak = p["streak"] if _d(p["last_active"]) and (today - _d(p["last_active"])).days <= 1 else 0
    return {
        "today": today.isoformat(),
        "player": {**p, "streak": streak, "level": lvl, "xp_level_start": xp_for_level(lvl),
                   "xp_next": xp_for_level(lvl + 1)},
        "patterns": pats,
        "problems": probs,
        "reviews_due": reviews_due(state, today),
        "totals": {"solved": sum(1 for x in probs if x["solves"]), "total": len(probs),
                   "mastered": sum(1 for x in pats if x["mastered"])},
        "log": state["log"][-40:],
        "lessons": state.get("lessons", {}),
        "lesson_info": {lid: {"title": l["title"], "before": l["before"]} for lid, l in LESSONS.items()},
        "bootcamp": BOOTCAMP,
    }
