"""Tests for entertainment & quiz features (Phase 8)."""
from src import auth
from src.features import entertainment, quiz


def _uid():
    return auth.register("player", "player@example.com", "pw12345")["user_id"]


def test_joke_returns_text():
    text = entertainment.joke()
    assert isinstance(text, str) and len(text) > 10


def test_entertainment_seeded_and_listed():
    picks = entertainment.recommend()
    assert len(picks) >= 3
    cats = entertainment.categories()
    assert "movie" in cats


def test_quiz_questions_loaded():
    qs = quiz.load_questions(limit=10)
    assert qs
    required = {"question", "correct_answer", "wrong1", "wrong2", "wrong3"}
    assert required.issubset(qs[0].keys())


def test_quiz_play_scoring():
    qs = quiz.load_questions(limit=3)
    perfect = quiz.play(qs, [q["correct_answer"] for q in qs])
    assert perfect == {"score": len(qs), "total": len(qs)}

    wrong = ["not the answer"] * len(qs)
    # Make sure 'not the answer' is genuinely wrong for at least one question.
    low = quiz.play(qs, wrong)
    assert low["total"] == len(qs) and low["score"] < low["total"]


def test_quiz_scores_recorded():
    uid = _uid()
    quiz.record(uid, "gaming", "easy", 2, 3)
    scores = quiz.scores(uid)
    assert scores[0] == {"category": "gaming", "difficulty": "easy", "score": 2, "total": 3, "played_at": scores[0]["played_at"]}


def test_daily_challenge_is_deterministic():
    d1 = quiz.daily_challenge(limit=3)
    d2 = quiz.daily_challenge(limit=3)
    assert [q["id"] for q in d1] == [q["id"] for q in d2]
