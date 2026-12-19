"""PixelPal - quiz features: questions, scoring, daily challenge.

Used by the Quiz screen and the /quiz chat command. The quiz is one of
the fully offline features - no AI needed to play or grade it.
"""
from src import database


def ensure_questions():
    """Make sure the starter quiz questions are in the database.

    Only adds the built-in questions when the quiz table is empty, so
    questions added later are kept safe.
    """
    database.init_db()
    database.seed_quiz_if_empty()


def load_questions(category=None, difficulty=None, limit=10):
    """Pull quiz questions. category/difficulty optional; difficulty in easy/medium/hard."""
    ensure_questions()
    return database.get_quiz_questions(category=category, difficulty=difficulty, limit=limit)


def play(questions, answers):
    """Grade a round.

    questions = list of quiz rows (dicts), answers = list of picked option strings
    (same order, same length). Returns {"score": int, "total": int}.

    A picked answer counts as correct if it matches the question's correct
    answer, ignoring extra spaces - so " RPG" still counts as "RPG".
    """
    ensure_questions()
    # zip(questions, answers) lines each question up with its picked
    # answer; sum(1 for ...) counts the matches.
    score = sum(1 for q, a in zip(questions, answers) if str(a).strip() == str(q["correct_answer"]).strip())
    return {"score": score, "total": len(questions)}


def record(user_id, category, difficulty, score, total):
    """Save a finished round's result to the quiz history, so it shows up
    on the History/Profile screens later."""
    ensure_questions()
    database.record_quiz_score(user_id, category, difficulty, score, total)


def scores(user_id):
    """All past quiz rounds for this user, most recent first."""
    return database.get_quiz_scores(user_id)


def daily_challenge(category=None, limit=5):
    """A short, deterministic round: the first `limit` questions for a category.

    Deterministic so everyone on the same day gets the same 'daily' set
    (no randomness needed, works offline). 'Deterministic' just means:
    same input, same result - no surprises between calls.
    """
    questions = load_questions(category=category, limit=limit)
    return questions
