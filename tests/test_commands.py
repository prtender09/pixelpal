"""Tests for the offline command system (Phase 5) - works with no AI at all."""
from src import auth
from src.bot import commands


def _uid():
    return auth.register("cmd", "cmd@example.com", "pw12345")["user_id"]


def test_help_lists_commands():
    out = commands.run_command(_uid(), "/help")
    for token in ("/games", "/quiz", "/joke", "/entertainment"):
        assert token in out


def test_games_command_shows_suggestions():
    out = commands.run_command(_uid(), "/games")
    assert "game suggestion" in out and "Minecraft" in out


def test_games_command_filter_multiplayer():
    out = commands.run_command(_uid(), "/games multiplayer")
    assert "Overwatch 2" in out or "League of Legends" in out


def test_joke_command():
    out = commands.run_command(_uid(), "/joke")
    assert out.startswith("😄")


def test_quiz_command_returns_question():
    out = commands.run_command(_uid(), "/quiz")
    assert "quiz" in out.lower() and "answer" in out.lower()


def test_entertainment_command():
    out = commands.run_command(_uid(), "/entertainment")
    assert "Pick of the day" in out


def test_unknown_command_gives_hint():
    out = commands.run_command(_uid(), "/nonsense")
    assert "Unknown command" in out


def test_plain_text_passed_through_to_ai():
    text = "recommend a cozy game"
    assert commands.run_command(_uid(), text) == text
