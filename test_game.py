from datetime import date, timedelta

import pytest

import game
from curriculum import PATTERNS, PROBLEMS

D0 = date(2026, 1, 1)


def solve(state, pid, today=D0, **kw):
    return game.record_accept(state, pid, today, **kw)


def test_curriculum_is_neetcode_150():
    assert len(PROBLEMS) == 150
    assert len({p["id"] for p in PROBLEMS}) == 150
    ids = {p["id"] for p in PATTERNS}
    assert all(pre in ids for p in PATTERNS for pre in p["prereqs"])
    assert all(p["pattern"] in ids for p in PROBLEMS)


def test_xp_hints_and_complexity():
    s = game.new_state()
    assert solve(s, 217)["xp"] == 10                      # Easy, no hints
    game.use_hint(s, 49); game.use_hint(s, 49)
    assert solve(s, 49, complexity_ok=True)["xp"] == 15   # 25 * (1 - 0.6) = 10, +5 complexity
    assert s["problems"]["49"]["hints"] == 0               # reset after solve


def test_unlock_after_three_solves():
    s = game.new_state()
    assert not game.is_unlocked(s, "two_pointers")
    for pid in (217, 242):
        solve(s, pid)
    assert not game.is_unlocked(s, "two_pointers")
    r = solve(s, 1)
    assert {"type": "unlocked", "pattern": "two_pointers"} in r["events"]
    assert {"type": "unlocked", "pattern": "stack"} in r["events"]
    with pytest.raises(ValueError):
        game.travel(s, "trees")


def test_reveal_requires_hints_and_delays_credit():
    s = game.new_state()
    with pytest.raises(ValueError):
        game.reveal(s, 217, D0)
    for _ in range(3):
        game.use_hint(s, 217)
    game.reveal(s, 217, D0)
    assert solve(s, 217)["counted"] is False
    r = solve(s, 217, today=D0 + timedelta(days=1))
    assert r["counted"] and r["xp"] == 1  # 10 * 0.1 (3 hints) * 0.5 -> 0.5 -> min 1


def test_spaced_repetition_and_mastery():
    s = game.new_state()
    for pid in (217, 49, 1):  # 3 clean solves incl. a Medium
        solve(s, pid)
    st = game.pattern_status(s, "arrays")
    assert st["cleared"] and not st["mastered"]
    assert game.reviews_due(s, D0) == []
    d1 = D0 + timedelta(days=1)
    assert game.reviews_due(s, d1) == ["arrays"]
    game.record_review(s, "arrays", True, d1)      # next in 3 days
    assert s["patterns"]["arrays"]["due"] == (d1 + timedelta(days=3)).isoformat()
    d4 = d1 + timedelta(days=3)
    game.record_review(s, "arrays", False, d4)     # lapse -> back to 1 day
    assert s["patterns"]["arrays"]["sr_idx"] == 0
    d5 = d4 + timedelta(days=1)
    game.record_review(s, "arrays", True, d5)
    d8 = d5 + timedelta(days=3)
    r = game.record_review(s, "arrays", True, d8)  # >= 7 days after first solve
    assert {"type": "mastered", "pattern": "arrays"} in r["events"]


def test_review_not_due_is_practice_only():
    s = game.new_state()
    solve(s, 217)
    r = game.record_review(s, "arrays", True, D0)
    assert r["scheduled"] is False and r["xp"] == 2


def test_streak_and_levels():
    s = game.new_state()
    solve(s, 217, today=D0)
    solve(s, 242, today=D0 + timedelta(days=1))
    assert s["player"]["streak"] == 2
    solve(s, 1, today=D0 + timedelta(days=3))
    assert s["player"]["streak"] == 1
    assert game.level_for(0) == 1 and game.level_for(50) == 2 and game.level_for(200) == 3


def test_boss_no_hints_double_xp():
    s = game.new_state()
    with pytest.raises(ValueError):
        game.use_hint(s, 128, boss=True)
    r = solve(s, 128, boss=True)
    assert r["xp"] == 50 and s["patterns"]["arrays"]["boss_defeated"]


def test_save_roundtrip(tmp_path):
    s = game.new_state()
    solve(s, 217)
    p = tmp_path / "save.json"
    game.save(s, str(p))
    assert game.load(str(p))["player"]["xp"] == 10
    v = game.view(game.load(str(p)), D0)
    assert v["totals"]["solved"] == 1 and v["player"]["level"] == 1


def test_late_complexity_bonus_once_same_day():
    s = game.new_state()
    d = date(2026, 11, 17)
    r = game.record_accept(s, 217, d)
    assert r["xp"] == 10
    assert game.award_complexity_bonus(s, 217, d)["xp"] == 5
    assert game.award_complexity_bonus(s, 217, d)["xp"] == 0          # only once
    game.record_accept(s, 242, d)
    assert game.award_complexity_bonus(s, 242, d + timedelta(days=1))["xp"] == 0  # not another day
    game.record_accept(s, 1, d, complexity_ok=True)
    assert game.award_complexity_bonus(s, 1, d)["xp"] == 0            # already had it
    assert s["player"]["xp"] == 10 + 5 + 10 + 15


def test_quests_need_training_then_follow_roadmap_order():
    s = game.new_state()
    assert game.quest_lock(s, 217) == "lesson"
    game.complete_lesson(s, "arrays", D0, 3, 4)
    assert game.quest_lock(s, 217) == "lesson"          # the Big-O prologue comes first
    game.complete_lesson(s, "prologue", D0, 0, 5)
    assert game.quest_lock(s, 217) is None               # first NeetCode quest opens
    assert game.quest_lock(s, 242) == "order"            # the next one waits its turn
    solve(s, 217)
    assert game.quest_lock(s, 242) is None
    assert game.quest_lock(s, 217) is None               # solved quests stay open for repeats
    for pid in (242, 1, 49):
        solve(s, pid)
    assert game.quest_lock(s, 347) == "lesson"           # Top K needs the advanced Arrays lesson
    assert game.lesson_needed(s, 347) == "arrays_2"
    game.complete_lesson(s, "arrays_2", D0, 0, 4)
    solve(s, 347)
    assert game.quest_lock(s, 271) is None               # premium
    assert game.quest_lock(s, 238) is None               # premium 271 doesn't block the road


def test_lesson_xp_only_first_time():
    s = game.new_state()
    assert game.complete_lesson(s, "arrays", D0, 4, 4)["xp"] == 10 + 2 * 4
    assert game.complete_lesson(s, "arrays", D0, 4, 4)["xp"] == 0
    assert game.complete_lesson(s, "stack", D0, 99, 3)["xp"] == 10 + 2 * 3   # clamped
    assert s["lessons"]["arrays"]["best"] == 4


def test_every_region_has_a_lesson_and_quizzes_are_correct():
    import contextlib, io
    from lessons import LESSONS
    assert {p["id"] for p in PATTERNS} | {"prologue"} <= set(LESSONS)
    for lid, lesson in LESSONS.items():
        kinds = [s["type"] for s in lesson["steps"]]
        assert "trace" in kinds and "choice" in kinds and kinds[-1] == "teach", lid
        for step in lesson["steps"]:
            if step["type"] != "choice":
                continue
            assert 0 <= step["answer"] < len(step["options"]), (lid, step["q"])
            if step["q"] == "What does this print?":       # run the code: the marked answer must be its output
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    exec(step["code"], {})
                assert buf.getvalue().strip() == step["options"][step["answer"]], (lid, step["code"])


def test_every_quest_gets_taught_before_it_and_advanced_lessons_cover_every_region():
    from curriculum import PROBLEM_BY_ID
    from lessons import LESSONS, region_lessons, required_lessons
    for lid, lesson in LESSONS.items():
        if lesson["before"] is not None:
            assert PROBLEM_BY_ID[lesson["before"]]["pattern"] == lesson["pattern"], lid
    for p in PATTERNS:
        assert len(region_lessons(p["id"])) >= 2, p["id"]          # basics plus advanced techniques
    for q in PROBLEMS:
        req = required_lessons(q["id"])
        assert req[:2] == ["prologue", q["pattern"]]
    assert required_lessons(297) == ["prologue", "trees", "trees_2", "trees_3"]   # serialize tree: Hard


def test_lesson_titles_fit_the_pixel_font():
    # Titles use "Press Start 2P", which has no glyphs for arrows, ×, ° etc.
    from lessons import LESSONS
    for lid, lesson in LESSONS.items():
        for t in [lesson["title"]] + [s.get("title", "") for s in lesson["steps"]]:
            assert t.isascii(), (lid, t)


def test_beginners_take_the_python_bootcamp_first():
    from lessons import BOOTCAMP
    s = game.new_state()
    game.set_track(s, "beginner")
    assert game.lesson_needed(s, 217) == BOOTCAMP[0]
    for lid in BOOTCAMP:
        assert game.quest_lock(s, 217) == "lesson"
        game.complete_lesson(s, lid, D0, 3, 3)
    assert game.lesson_needed(s, 217) == "prologue"     # then Big-O, then the region
    coder = game.new_state()
    game.set_track(coder, "coder")
    assert game.lesson_needed(coder, 217) == "prologue"  # bootcamp is optional for coders
    with pytest.raises(ValueError):
        game.set_track(s, "wizard")


def test_bootcamp_quizzes_all_have_hints():
    from lessons import BOOTCAMP, LESSONS
    for lid in BOOTCAMP:
        for st in LESSONS[lid]["steps"]:
            if st["type"] == "choice":
                assert st["hint"], (lid, st["q"])


def test_long_cards_are_split_into_bite_size_pieces():
    from lessons import LESSONS, bite_size
    for lid, lesson in LESSONS.items():
        steps = bite_size(lesson["steps"])
        codes = [s["code"] for s in lesson["steps"] if s["type"] == "read" and s.get("code")]
        assert [s["code"] for s in steps if s["type"] == "read" and s.get("code")] == codes, lid  # no code lost
        for s in steps:
            if s["type"] == "read":
                bullets = [ln for ln in s["text"].split("\n") if ln.startswith("- ")]
                assert len(bullets) <= 3 or sum(len(b.split()) for b in bullets) < 60, (lid, s["title"])
