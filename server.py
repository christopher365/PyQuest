"""PyQuest server: serves the pixel game and owns all state.

Run:  python server.py   then open http://localhost:5050
The Oracle uses the Gemini API (free tier works): set GEMINI_API_KEY from
https://aistudio.google.com/apikey. Without it the game still works: hints come from the
built-in spellbook and ambushes use built-in prompts.
"""
from __future__ import annotations

import json
import os
import random
import secrets
import threading
import time
from datetime import date

from flask import Flask, Response, jsonify, request, send_from_directory

import game
from curriculum import PATTERN_BY_ID, PATTERNS, PROBLEM_BY_ID
from lessons import LESSONS, bite_size, quiz_count

HERE = os.path.dirname(os.path.abspath(__file__))


def load_dotenv(path):
    """Read KEY=value lines from a local .env file (real environment variables win)."""
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_dotenv(os.path.join(HERE, ".env"))
os.environ.setdefault("FLASK_SKIP_DOTENV", "1")  # we read .env ourselves; silences Flask's python-dotenv tip
SAVE_PATH = os.environ.get("PYQUEST_SAVE", os.path.join(HERE, "save.json"))
CHAT_PATH = os.environ.get("PYQUEST_CHATS", os.path.join(HERE, "chats.json"))
# Free-tier Gemini models, best first. When one is overloaded, out of free quota or slow, the
# server moves down the list and skips that model for a few minutes.
MODELS = [m.strip() for m in os.environ.get(
    "PYQUEST_MODELS", "gemini-3.8-flash,gemini-3.6-flash,gemini-3.5-flash-lite").split(",") if m.strip()]
MODEL = MODELS[0]
COOLDOWN_SECONDS = 300
_cooling: dict[str, float] = {}

app = Flask(__name__, static_folder="static", static_url_path="/static")
lock = threading.Lock()
ambushes: dict[str, dict] = {}

# ---------------- Gemini client (optional) ----------------
try:
    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types
    AI_ON = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
    # Reads GEMINI_API_KEY / GOOGLE_API_KEY. No SDK retries and a 15s cap: an overloaded model
    # can take a minute just to say so, and switching models is faster than waiting.
    client = genai.Client(http_options=types.HttpOptions(
        timeout=15_000, retry_options=types.HttpRetryOptions(attempts=1),
    )) if AI_ON else None
except Exception:  # SDK missing
    client, AI_ON = None, False


def should_fallback(e) -> bool:
    """Quota exhausted (429), overloaded (5xx) or timed out / unreachable: try the next model.
    Bad requests and bad keys (other 4xx) are not the model's fault, so they don't fall back."""
    code = getattr(e, "code", None)
    if isinstance(code, int):
        return code == 429 or code >= 500
    return True  # timeouts and connection errors


def mark_busy(model):
    _cooling[model] = time.time() + COOLDOWN_SECONDS


def models_to_try():
    """Healthy models first (in preference order), then cooling-down ones as a last resort."""
    now = time.time()
    ready = [m for m in MODELS if _cooling.get(m, 0) <= now]
    return ready + [m for m in MODELS if m not in ready]


def friendly_error(e) -> str:
    code = getattr(e, "code", None)
    msg = str(getattr(e, "message", "") or e)
    if code == 429:
        return "The Oracle is resting: free-tier limit reached. Wait a minute (or until tomorrow for daily limits)."
    if code in (400, 401, 403) and "key" in msg.lower():
        return "The Oracle rejected your API key. Check GEMINI_API_KEY."
    if code and code >= 500:
        return "The Oracle's tower is overloaded (all Gemini models are busy). Try again shortly."
    if not code:
        return "Couldn't reach the Oracle (timed out or offline). Try again shortly."
    return f"Oracle error {code}: {msg[:200]}"


def generate_json(prompt, schema, thinking="LOW"):
    """One-shot structured JSON call with the free-quota fallback. Returns dict or raises."""
    last = None
    for model in models_to_try():
        try:
            resp = client.models.generate_content(
                model=model, contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json", response_json_schema=schema,
                    thinking_config=types.ThinkingConfig(thinking_level=thinking)),
            )
            if not resp.text:
                return None  # blocked or empty
            return json.loads(resp.text)
        except Exception as e:
            last = e
            if not should_fallback(e):
                raise
            mark_busy(model)
    raise last


def today() -> date:
    override = os.environ.get("PYQUEST_TODAY")  # handy for testing reviews
    return date.fromisoformat(override) if override else date.today()


def load_state():
    return game.load(SAVE_PATH)


def load_chats():
    if not os.path.exists(CHAT_PATH):
        return {}
    with open(CHAT_PATH) as f:
        return json.load(f)


def save_chats(chats):
    tmp = CHAT_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(chats, f)
    os.replace(tmp, CHAT_PATH)


# ---------------- Tutor prompt ----------------
# Kept constant; per-quest context goes into [ENGINE] notes inside user turns.
ORACLE_SYSTEM = """You are the Oracle in PyQuest, a pixel-art RPG where the player learns data structures and algorithms in Python by solving the NeetCode 150 on LeetCode.

The player is a first-year computer science student with a short attention span. Most know basic Python (loops, lists, functions) but are new to algorithms and Big-O; an [ENGINE] note tells you when the player is a complete beginner.

You are a Socratic tutor first and a narrator second. Keep replies short: under about 80 words, at most three short paragraphs, and end with exactly ONE question or one concrete next step. No in-world flavor except, rarely, a few words. Longer replies are allowed only when showing an unlocked solution.

Explain any jargon in plain words the first time (for example "hash set: a set that checks membership in one step"). Write complexity as plain text like O(n^2), never LaTeX or $ signs.

Make it work, then make it fast: if the player proposes a brute-force idea, praise it, let them code it first if they want, and then ask how it scales. Never dismiss a working idea. Celebrate small wins in a few words.

Python focus. The player is learning Python through these problems. Prefer idiomatic Python 3: enumerate, zip, slicing, dict and set, collections.Counter / defaultdict / deque, heapq, bisect, functools.cache. When their Python is buggy or clumsy, name the specific idiom that helps. Use LeetCode's `class Solution` method signatures.

How the game works:
- The game engine, not you, tracks XP, hints and progress. Engine notes appear in square brackets starting with [ENGINE]; follow them. Never claim to award XP or change progress.
- LeetCode is the judge. Don't declare code correct or incorrect with certainty; point at what looks suspicious and how to test it.
- Use the problem's real LeetCode name. You may summarize it briefly; the player reads the full statement on LeetCode.

Teaching rules:
- Never write a complete solution unless an [ENGINE] note says the solution is unlocked. Otherwise teach with questions, tiny examples, variable traces, and at most a few lines showing one Python idiom.
- If the player asks for the answer before it's unlocked, kindly point them to the Hint button and give them one question to think about.
- When the engine requests a hint level: 1 = a guiding question about the constraints or what needs tracking; 2 = name the pattern and why it fits, plus the Python tool that helps, no code; 3 = pseudocode or a few lines for only the step they are stuck on.
- When the player shares code or a failing test, find the specific misconception: off-by-one at boundaries, loop state that never changes, a shared list mutated during backtracking (missing path[:] copy), greedy where DP is needed, slow operations (list.pop(0), `x in list` inside a loop), Python gotchas like [[0]*n]*m or mutable default arguments. Ask a question that lets them discover it, for example tracing a tiny input.
- Keep coming back to pattern recognition: what words in the statement signal this approach?

Format: plain markdown, code in ```python fences."""


def engine_note(action: str, prob: dict, pr: dict, boss: bool) -> str:
    if action == "hint":
        return f"[ENGINE] The player spent hint {pr['hints']} of 3. Give hint level {pr['hints']}."
    if action == "reveal":
        return ("[ENGINE] Solution unlocked after three hints. Show a clean, idiomatic Python solution, "
                "explain the key insight, give time and space complexity, and list the Python features it "
                "uses. Remind them the engine asks for a blank-editor re-solve tomorrow to earn the XP.")
    if action == "fail":
        return "[ENGINE] The player reports LeetCode rejected their submission. Diagnose without rewriting their code."
    if boss:
        return "[ENGINE] Guardian battle in progress: no hints or approach suggestions."
    return ""


def context_note(prob: dict, boss: bool, track=None) -> str:
    pat = PATTERN_BY_ID[prob["pattern"]]
    diff = {"E": "Easy", "M": "Medium", "H": "Hard"}[prob["diff"]]
    note = (f"[ENGINE] Current quest at {pat['place']} ({pat['name']}): LeetCode {prob['id']}. "
            f"{prob['title']} ({diff}). The player already has the problem open on LeetCode. ")
    if track == "beginner":
        note += ("The player is on the BEGINNER track: they had never coded before and just finished a short Python "
                 "bootcamp (variables, lists, loops, if, functions/return, sets, dicts, the LeetCode template). "
                 "Use plain words, explain any Python syntax you mention, and prefer tiny concrete examples. ")
    if boss:
        note += ("This is a GUARDIAN BATTLE: hints are disabled. Give no hints or approach suggestions; "
                 "you may only clarify what the problem statement asks. ")
    return note


def quest_card(prob: dict, boss: bool) -> str:
    """Instant, local quest opener: no waiting on the model before the player can start."""
    pat = PATTERN_BY_ID[prob["pattern"]]
    if boss:
        return (f"**Guardian battle: {prob['title']}.** No hints this time. Show what you know.\n\n"
                f"1. Open it on LeetCode and read it.\n"
                f"2. Say your plan in one sentence, then code it.\n"
                f"3. Submit, then press **ACCEPTED!** or **FAILED**.")
    tell = pat["tells"][0] if pat["tells"] else ""
    return (f"**Quest: {prob['title']}.** Four small steps:\n\n"
            f"1. Open it on LeetCode and read it (about 2 minutes).\n"
            f"2. Type your first idea here in one sentence. Brute force is totally fine.\n"
            f"3. Code it. Make it work, then make it fast.\n"
            f"4. Submit, then press **ACCEPTED!** or **FAILED**.\n\n"
            f"Signal to look for in this region: *{tell}*")


def sse(obj) -> str:
    return f"data: {json.dumps(obj)}\n\n"


def offline_hint(prob, level):
    pat = PATTERN_BY_ID[prob["pattern"]]
    if level == 1:
        return "**Hint 1.** Look for these signals in the statement: " + "; ".join(pat["tells"]) + ". Which one applies here, and what would you need to remember as you scan the input?"
    if level == 2:
        sp = pat["spells"][0]
        return f"**Hint 2.** This is a **{pat['name']}** problem. A useful Python spell: *{sp['name']}*. {sp['note']}"
    sp = pat["spells"][min(1, len(pat["spells"]) - 1)]
    return f"**Hint 3.** Here is the shape of the key step:\n```python\n{sp['code']}\n```\nAdapt it to this problem."


# ---------------- Routes: state ----------------

@app.get("/")
def index():
    return send_from_directory(os.path.join(HERE, "static"), "index.html")


@app.get("/api/state")
def get_state():
    with lock:
        v = game.view(load_state(), today())
    v["ai"] = AI_ON
    v["model"] = MODEL if AI_ON else None
    return jsonify(v)


def mutate(fn):
    with lock:
        s = load_state()
        result = fn(s)
        game.save(s, SAVE_PATH)
        return result


@app.post("/api/name")
def set_name():
    name = (request.json or {}).get("name", "")
    mutate(lambda s: game.set_name(s, name))
    return jsonify(ok=True)


@app.post("/api/track")
def set_track():
    try:
        mutate(lambda s: game.set_track(s, (request.json or {}).get("track", "")))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(ok=True)


@app.post("/api/travel")
def travel():
    pat = (request.json or {}).get("pattern")
    try:
        mutate(lambda s: game.travel(s, pat))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    return jsonify(ok=True)


@app.post("/api/fail")
def fail():
    pid = int(request.json["problem_id"])
    mutate(lambda s: game.record_fail(s, pid, today()))
    return jsonify(ok=True)


# ---------------- Routes: Oracle chat ----------------

@app.get("/api/chat/<int:pid>")
def chat_history(pid):
    with lock:
        c = load_chats().get(str(pid), {"display": []})
    return jsonify(display=c["display"])


@app.delete("/api/chat/<int:pid>")
def chat_reset(pid):
    with lock:
        chats = load_chats()
        chats.pop(str(pid), None)
        save_chats(chats)
    return jsonify(ok=True)


LOCK_MESSAGES = {
    "lesson": "Finish the Training this quest needs first: it teaches the technique it uses.",
    "order": "Quests follow the NeetCode roadmap. Solve the earlier quests in this region first.",
}


def check_open(s, pid, boss=False):
    """Server-side guard so quests can't be started out of roadmap order."""
    if boss:
        if not game.pattern_status(s, PROBLEM_BY_ID[pid]["pattern"])["cleared"]:
            raise ValueError("The Guardian only appears once this region is cleared.")
        return
    why = game.quest_lock(s, pid)
    if why:
        raise ValueError(LOCK_MESSAGES[why])


@app.post("/api/chat/<int:pid>")
def chat(pid):
    body = request.json or {}
    action = body.get("action", "chat")  # start | chat | hint | reveal | fail
    text = (body.get("text") or "").strip()[:8000]
    boss = bool(body.get("boss"))
    prob = PROBLEM_BY_ID[pid]

    # Engine-side bookkeeping first: the engine is the source of truth for hints.
    try:
        with lock:
            s = load_state()
            check_open(s, pid, boss)
            if action == "hint":
                game.use_hint(s, pid, boss=boss)
            elif action == "reveal":
                game.reveal(s, pid, today())
            elif action == "fail":
                game.record_fail(s, pid, today())
            game.save(s, SAVE_PATH)
            pr = game._prob(s, pid)
    except ValueError as e:
        return jsonify(error=str(e)), 400

    label = {"hint": f"Hint {pr['hints']}/3", "reveal": "Reveal solution", "fail": "Submission failed",
             "start": "Quest accepted"}.get(action)

    if action == "start" or not AI_ON:
        if action == "start":
            reply = quest_card(prob, boss)
        elif action == "hint":
            reply = offline_hint(prob, pr["hints"])
        elif action == "reveal":
            reply = "The Oracle needs an API key to reveal solutions. Check NeetCode's video for this problem, then re-solve tomorrow."
        else:
            reply = "The Oracle is asleep. Add a free GEMINI_API_KEY and restart the server to chat."

        def gen_off():
            yield sse({"text": reply})
            yield sse({"done": True, "hints": pr["hints"]})
        with lock:
            chats = load_chats()
            c = chats.setdefault(str(pid), {"messages": [], "display": []})
            if label or text:
                c["display"].append({"role": "user", "text": text, "label": label})
            c["display"].append({"role": "oracle", "text": reply})
            save_chats(chats)
        return Response(gen_off(), mimetype="text/event-stream")

    with lock:
        chats = load_chats()
        convo = chats.get(str(pid), {})
    # History is stored exactly as the SDK returned it (including thought signatures) and replayed unchanged.
    stored = convo.get("gemini", [])
    note = engine_note(action, prob, pr, boss)
    if not stored:  # first model turn of this quest: tell the model which problem we're on
        note = context_note(prob, boss, s["player"].get("track")) + note
    user_content = "\n\n".join(x for x in (note, text) if x) or "(continue)"
    stored_model = convo.get("gemini_model")

    def history_for(model):
        # Thought signatures are tied to the model that wrote them; drop them if the model changed.
        out = []
        for h in stored:
            h = dict(h)
            if model != stored_model:
                h["parts"] = [{k: v for k, v in p.items() if k != "thought_signature"} for p in h.get("parts", [])]
            out.append(types.Content.model_validate(h))
        return out

    def gen():
        parts, chat = [], None
        candidates = models_to_try()
        used = None
        for i, model in enumerate(candidates):
            chat = client.chats.create(
                model=model, history=history_for(model),
                config=types.GenerateContentConfig(
                    system_instruction=ORACLE_SYSTEM,
                    thinking_config=types.ThinkingConfig(thinking_level="LOW")),
            )
            try:
                for chunk in chat.send_message_stream(user_content):
                    if chunk.text:
                        parts.append(chunk.text)
                        yield sse({"text": chunk.text})
                used = model
                break
            except Exception as e:
                # Busy, out of free quota or too slow before any output: quietly try the next model.
                if should_fallback(e) and not parts:
                    mark_busy(model)
                    if i + 1 < len(candidates):
                        continue
                yield sse({"error": friendly_error(e)})
                return

        if not parts:
            yield sse({"error": "The Oracle stayed silent (the reply was blocked or empty). Try rephrasing."})
            return

        with lock:
            chats = load_chats()
            c = chats.setdefault(str(pid), {"display": []})
            # Streaming records each chunk as its own turn; merge consecutive same-role turns.
            merged = []
            for h in chat.get_history():
                d = h.model_dump(mode="json", exclude_none=True)
                if merged and merged[-1].get("role") == d.get("role"):
                    merged[-1]["parts"] = merged[-1].get("parts", []) + d.get("parts", [])
                else:
                    merged.append(d)
            c["gemini"] = merged
            c["gemini_model"] = used
            c["display"].append({"role": "user", "text": text, "label": label})
            c["display"].append({"role": "oracle", "text": "".join(parts)})
            save_chats(chats)
        yield sse({"done": True, "hints": pr["hints"]})

    return Response(gen(), mimetype="text/event-stream", headers={"Cache-Control": "no-cache"})


# ---------------- Routes: submitting an Accepted solution ----------------

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "complexity_correct": {"type": "boolean"},
        "complexity_note": {"type": "string"},
        "praise": {"type": "string"},
        "pythonic_tips": {"type": "array", "items": {"type": "string"}},
        "takeaway": {"type": "string"},
    },
    "required": ["complexity_correct", "complexity_note", "praise", "pythonic_tips", "takeaway"],
    "additionalProperties": False,
}


def judge(prob, code, t, sp):
    prompt = (
        f"A first-year CS student's Python solution to LeetCode {prob['id']}. {prob['title']} was Accepted.\n"
        f"They claim time complexity: {t or '(not given)'}; space complexity: {sp or '(not given)'}.\n\n"
        f"```python\n{code}\n```\n\n"
        "1. complexity_correct: true only if BOTH claims are given and correct for this exact code "
        "(accept equivalent notation such as O(N) for O(n), and treat the output array as not counting "
        "toward space if the learner's claim implies that).\n"
        "2. complexity_note: one sentence giving the correct complexities and why.\n"
        "3. praise: one specific sentence on what they did well.\n"
        "4. pythonic_tips: up to 2 concrete suggestions to make THIS code more idiomatic or efficient Python, "
        "each referencing their code, one short sentence each. Empty list if it is already clean.\n"
        "5. takeaway: the one reusable idea from this problem to remember next time, under 15 words.\n"
        "Use plain words a beginner understands. Write complexity as plain text like O(n^2), never LaTeX."
    )
    return generate_json(prompt, JUDGE_SCHEMA, thinking="MEDIUM")


# ---------------- Routes: Training lessons ----------------

@app.get("/api/lesson/<lesson_id>")
def lesson(lesson_id):
    if lesson_id not in LESSONS:
        return jsonify(error="No such lesson."), 404
    lesson = LESSONS[lesson_id]
    return jsonify(id=lesson_id, **{**lesson, "steps": bite_size(lesson["steps"])})


@app.post("/api/lesson/<lesson_id>/complete")
def lesson_complete(lesson_id):
    if lesson_id not in LESSONS:
        return jsonify(error="No such lesson."), 404
    b = request.json or {}
    total = quiz_count(lesson_id)
    return jsonify(mutate(lambda s: game.complete_lesson(s, lesson_id, today(), int(b.get("correct", 0)), total)))


TEACH_SCHEMA = {
    "type": "object",
    "properties": {"verdict": {"type": "string", "enum": ["nailed", "close", "missing"]},
                   "feedback": {"type": "string"}},
    "required": ["verdict", "feedback"],
    "additionalProperties": False,
}


@app.post("/api/teach")
def teach_back():
    """'Explain it back': the student restates the idea; the Oracle checks it against the model answer."""
    b = request.json or {}
    lid, text = b.get("lesson"), (b.get("text") or "").strip()[:1500]
    if lid not in LESSONS or not text:
        return jsonify(error="Write a sentence or two first."), 400
    step = next(s for s in LESSONS[lid]["steps"] if s["type"] == "teach")
    if not AI_ON:
        return jsonify(verdict=None, feedback="The Oracle is asleep (no API key). Compare your answer with the model answer.",
                       model=step["model"])
    try:
        d = generate_json(
            f"A first-year CS student just finished a lesson on '{LESSONS[lid]['title']}' and was asked: "
            f"\"{step['q']}\"\nModel answer: {step['model']}\nStudent answer: {text}\n\n"
            "verdict: 'nailed' if the student's answer captures the key idea (wording can differ), 'close' if partly "
            "right, 'missing' if it misses the key idea. feedback: under 40 words, plain and encouraging; say what "
            "they got right and the one thing to add or fix. No LaTeX.", TEACH_SCHEMA, thinking="LOW")
    except Exception as e:
        return jsonify(verdict=None, feedback=f"{friendly_error(e)} Compare with the model answer.", model=step["model"])
    return jsonify(verdict=d.get("verdict"), feedback=d.get("feedback", ""), model=step["model"])


@app.post("/api/accept")
def accept():
    """Award XP instantly; the (slow) code review is a separate call so the reward never waits on the model."""
    b = request.json or {}
    pid = int(b["problem_id"])
    boss = bool(b.get("boss"))

    def act(s):
        check_open(s, pid, boss)
        return game.record_accept(s, pid, today(), boss=boss)
    try:
        result = mutate(act)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    result["review_pending"] = bool(AI_ON and result.get("counted") and (b.get("code") or "").strip())
    if (b.get("code") or "").strip() and not AI_ON:
        result["review_error"] = "Code review needs a GEMINI_API_KEY; no complexity bonus offline."
    return jsonify(result)


@app.post("/api/review")
def review():
    b = request.json or {}
    pid = int(b["problem_id"])
    code = (b.get("code") or "").strip()[:12000]
    t, sp = (b.get("time") or "").strip()[:40], (b.get("space") or "").strip()[:40]
    if not (AI_ON and code):
        return jsonify(error="Nothing to review."), 400
    try:
        rv = judge(PROBLEM_BY_ID[pid], code, t, sp)
    except Exception as e:
        return jsonify(error=f"Code review unavailable: {friendly_error(e)}"), 503
    bonus = mutate(lambda s: game.award_complexity_bonus(s, pid, today())) if rv.get("complexity_correct") \
        else {"xp": 0, "events": []}
    return jsonify(review=rv, bonus=bonus)


# ---------------- Routes: Ambush (pattern-recognition review) ----------------

AMBUSH_SCHEMA = {
    "type": "object",
    "properties": {"statement": {"type": "string"}, "tell": {"type": "string"}},
    "required": ["statement", "tell"],
    "additionalProperties": False,
}


def gen_ambush_statement(pat):
    if AI_ON:
        try:
            d = generate_json(
                f"Write an ORIGINAL short coding-interview problem statement (2-3 sentences, plain "
                f"language, no title) whose best solution uses the pattern '{pat['name']}'. Do not name "
                f"the pattern or any data structure. Don't copy any LeetCode problem text; invent a fresh "
                f"everyday scenario (seed {random.randint(0, 10**6)}). Then give 'tell': the exact words "
                f"or constraint in your statement that signal the pattern, and why, in under 20 words.",
                AMBUSH_SCHEMA, thinking="LOW")
            if d and d.get("statement") and d.get("tell"):
                return d["statement"], d["tell"]
        except Exception:
            pass  # fall back to the built-in prompts
    a = random.choice(pat["ambush"])
    return a["s"], a["tell"]


@app.get("/api/ambush")
def ambush():
    with lock:
        s = load_state()
        due = game.reviews_due(s, today())
        practiced = [pid for pid, p in s["patterns"].items() if p.get("first_solve")]
        unlocked = [p["id"] for p in PATTERNS if game.is_unlocked(s, p["id"])]
    want = request.args.get("pattern")
    if want and want in practiced:
        pat_id = want
    elif due:
        pat_id = due[0]
    elif practiced:
        pat_id = random.choice(practiced)
    else:
        return jsonify(error="Solve a quest first. Ambushes test patterns you've already met."), 400
    pat = PATTERN_BY_ID[pat_id]
    statement, tell = gen_ambush_statement(pat)
    others = [p for p in unlocked if p != pat_id]
    rest = [p["id"] for p in PATTERNS if p["id"] not in others and p["id"] != pat_id]
    random.shuffle(others); random.shuffle(rest)
    opts = (others + rest)[:3] + [pat_id]
    random.shuffle(opts)
    token = secrets.token_hex(8)
    ambushes[token] = {"pattern": pat_id, "tell": tell}
    return jsonify(token=token, statement=statement, scheduled=pat_id in due, seconds=30,
                   options=[{"id": o, "name": PATTERN_BY_ID[o]["name"]} for o in opts])


@app.post("/api/ambush")
def ambush_answer():
    b = request.json or {}
    a = ambushes.pop(b.get("token", ""), None)
    if not a:
        return jsonify(error="That ambush already fled."), 400
    passed = b.get("choice") == a["pattern"]
    result = mutate(lambda s: game.record_review(s, a["pattern"], passed, today()))
    pat = PATTERN_BY_ID[a["pattern"]]
    return jsonify(passed=passed, answer=a["pattern"], answer_name=pat["name"], tell=a["tell"], **result)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    print(f"\n  PyQuest running at http://localhost:{port}   (Oracle: {'ON, ' + MODEL if AI_ON else 'offline'})\n")
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
