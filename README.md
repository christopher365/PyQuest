# PyQuest

A 2D pixel-art RPG for learning Python and algorithms through the NeetCode 150.
You walk a map of 18 regions (one per pattern), solve real LeetCode problems in Python,
and Gemini, playing "the Oracle," tutors you Socratically. The Gemini free tier is enough.

## Quick start

You need **Python 3.11 or newer** and **git**. Everything runs on your own computer.

**macOS / Linux**

```bash
git clone https://github.com/christopher365/PyQuest.git
cd PyQuest
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # then paste your Gemini key into .env (optional)
.venv/bin/python server.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/christopher365/PyQuest.git
cd PyQuest
py -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env      # then paste your Gemini key into .env (optional)
.venv\Scripts\python server.py
```

Then open **http://localhost:5050** and pick a name.

### The Gemini key (free, optional)

1. Get a key at https://aistudio.google.com/apikey (a Google account is enough; the free tier covers this game).
2. Put it in `.env` as `GEMINI_API_KEY=...`. That file is git-ignored, so it never gets committed.
3. Restart the server. The bottom-left of the map says **Oracle awake** when it worked.

Without a key the game still works: hints come from the built-in Spellbook and Ambushes use
built-in prompts. You only lose the chat tutor and code reviews.

**Privacy:** on Gemini's free tier, Google may use what you send to improve its products. Don't
paste anything private into the Oracle. Your progress (`save.json`) stays on your machine.

## How it plays

| Thing | What it is |
|---|---|
| **Python Bootcamp** | New to coding? Pick "I'm new to coding" and you start with 4 short lessons from zero: variables, lists, loops, if, functions and return, sets and dicts, and how to fill in LeetCode's code template. Already code? It's optional. |
| **Training** | Before your first quest you take a short Big-O prologue, and every region opens with a hands-on lesson: step-by-step animations of the pattern, quick quizzes (predict the output, fill the blank, pick the Big-O) and a "teach it back" question the Oracle checks. Each region also has advanced-technique lessons (monotonic stacks, union-find, interval DP, and more) that unlock right before the first quest that needs them, so every Easy, Medium and Hard quest is taught before you face it. Built for short attention spans: one idea per card, a hint after a wrong guess (the answer and why after a second), and tap any dotted word for a plain-English definition. |
| **Regions** | One per NeetCode pattern. Roads follow the NeetCode roadmap, and a region unlocks when its prerequisites are cleared. |
| **Quests** | Real LeetCode problems, unlocked one at a time in NeetCode 150 order (Premium problems never block the road). Solve them on LeetCode in Python, then press **ACCEPTED!** LeetCode is the judge. |
| **Oracle** | Gemini as a Socratic tutor. It won't hand you the answer. Paste failing tests to get your bug diagnosed. |
| **Hints** | 3 per quest, each -30% XP. After 3 you may Reveal, but XP only counts after a blank-editor re-solve the next day. |
| **Clear** | 3 solves in a region. This opens the roads beyond and summons the region's **Guardian** (no hints, x2 XP). |
| **Ambush** | Spaced-repetition review. A Bug describes a fresh problem and you name the pattern in 30s. Intervals: 1, 3, 7, 14, 30 days. |
| **Mastery ★** | 3 solves with ≤1 hint (one Medium+) plus an Ambush won 7+ days after your first solve. |
| **Spellbook** | The Python idioms each pattern needs (Counter, deque, heapq, bisect, @cache, ...). |
| **Code review** | Paste your accepted code and state its complexity. The Oracle checks it (+5 XP if correct) and suggests more Pythonic style. |

### Built for short attention spans

- **Instant start.** Opening a quest shows a 4-step card right away; the Oracle only gets called when you talk to it.
- **▶ NEXT QUEST** (or **N**) always picks what to do next, and the reward screen offers the next quest too.
- **Today's goal**: one quest plus any due Ambushes. Small enough to finish, enough to keep a streak.
- **Focus timer**: after 12 minutes stuck, a nudge to take a hint (cheaper than quitting); at 25, a break.
- **Short tutor replies** (about 80 words, one question each, plain-text Big-O, brute force welcome).
- **Instant XP, review after.** The code review loads in after the reward, ends with a one-line
  "Remember this" takeaway, and can still add the +5 complexity bonus. Big-O is picked from buttons.

Keys: **N** next quest, arrow keys / WASD to walk, **B** spellbook, **J** journey, **?** help, **Esc** close.

## Design

- **Code owns the state, the AI owns the teaching.** XP, unlocks, review dates and mastery
  live in `game.py` (unit tested) and `save.json`. The LLM never edits progress.
- Tutor conversations are stored in `chats.json` exactly as the Gemini SDK returns them
  (thought signatures included) and replayed unchanged, with a fixed system instruction.
- The key is read from `.env` (git-ignored) or the `GEMINI_API_KEY` environment variable.
- Models, best first: `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`. If one is
  overloaded, out of free quota or slower than 15s, the server moves to the next and skips the
  busy one for 5 minutes. Override the list with `PYQUEST_MODELS` (comma-separated).
- Free-tier note: Google may use free-tier prompts to improve its products. Don't paste
  anything private into the Oracle.

## Files

- `curriculum.py`: the 150 problems, roadmap graph, spells, tells, offline ambush prompts
- `lessons.py`: the Training lessons (prologue, a basics lesson per region, and advanced-technique lessons placed before the quests that need them); every predict-the-output quiz is verified by the tests
- `game.py`: XP / levels / unlocks / spaced repetition / mastery
- `server.py`: Flask API and Gemini calls (tutor chat, code review, ambush generation)
- `static/`: canvas pixel world (`world.js`, `sprites.js`), UI (`ui.js`), chiptune SFX (`audio.js`)
- `test_game.py`: run with `python -m pytest`

To test reviews without waiting days, start the server with `PYQUEST_TODAY=YYYY-MM-DD` set to a future date.
To reset progress, delete `save.json` and `chats.json`.

## Credits

Problem list follows the [NeetCode 150](https://neetcode.io/practice) roadmap. Problems link to
[LeetCode](https://leetcode.com); you solve and submit them there. PyQuest is an independent
fan-made study tool, not affiliated with LeetCode or NeetCode.

## License

[MIT](LICENSE) © 2026 Christopher Miranda
