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
