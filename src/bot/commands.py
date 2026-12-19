"""PixelPal - offline command system.

These features work with zero AI: no Ollama, no internet. Typed into the
chat box they start with '/'. So the app stays useful even when the
local AI model is not running.
"""
import random
from src.features import games, entertainment, quiz

# The text shown when the user types /help - a friendly list of the things
# that keep working even with zero AI running.
HELP_TEXT = (
    "Here's what I can do without any AI - these work fully offline:\n"
    "  /help - show this list\n"
    "  /games - get some game suggestions\n"
    "  /games <filter> - narrow them down: a genre, 'multiplayer', 'casual', 'competitive' or 'story'\n"
    "  /quiz - play a quick 3-question quiz\n"
    "  /joke - hear a joke\n"
    "  /entertainment - get a movie/TV/music pick\n"
    "For everything else, just type it and I'll chat - that part needs Ollama running on your PC."
)


def run_command(user_id, text):
    """Handle a '/' command. Returns the reply text to show in chat.

    Args: user_id is who typed it (their favourites/settings are used),
    text is what they typed (e.g. "/games multiplayer").

    Unknown commands and plain text are returned as-is for the caller to
    decide (plain text goes to the AI, unknown commands get a hint).
    """
    text = (text or "").strip()
    if not text.startswith("/"):
        return text  # not a command - let the caller route it to the AI

    # Split into the command word and everything after it.
    # maxsplit=1 means only the first space cuts - "games racing" keeps "racing" intact.
    parts = text.split(maxsplit=1)
    cmd = parts[0].lower()  # so "/Games" and "/games" both work
    arg = parts[1].strip() if len(parts) > 1 else ""

    if cmd == "/help":
        return HELP_TEXT

    if cmd == "/games":
        return _games_cmd(arg)

    if cmd == "/joke":
        return "😄 " + entertainment.joke()

    if cmd == "/quiz":
        return _quiz_cmd()

    if cmd == "/entertainment":
        return _entertainment_cmd()

    return "Unknown command - I don't recognise that one. Try /help to see what I can do!"


def _games_cmd(arg):
    """/games -> top picks; /games <filter> -> filter the catalogue."""
    # Work in lower case so "Multiplayer" and "multiplayer" both match.
    arg_l = arg.lower()
    if arg_l in ("multiplayer", "singleplayer"):
        hits = games.recommend(mode=arg_l)
    elif arg_l in ("casual", "competitive", "story"):
        hits = games.recommend(style=arg_l)
    elif arg_l:
        # Treat the arg as a genre name; if nothing matches it, fall
        # back to showing general recommendations instead of nothing.
        hits = games.recommend(genre=arg) or games.recommend()
    else:
        hits = games.recommend()
    if not hits:
        return "Nothing matches that filter yet — try a different one, or add a game yourself!"
    lines = [f"🎮 Here are {len(hits)} game suggestion(s):"]
    for g in hits:
        lines.append(f"  • {g['name']} ({g['genre']}, {g['mode']}) — {g['description']}")
    return "\n".join(lines)


def _quiz_cmd():
    """Build a 3-question quiz straight in the chat as plain text.

    The questions come from the stored quiz bank (no AI involved), and
    the four answer options are shuffled so the right one isn't always
    the first letter.
    """
    qs = quiz.daily_challenge(limit=3)
    if not qs:
        return "No quiz questions to play with yet — check back soon!"
    lines = ["🧠 Quick quiz — let's answer 3 questions:"]
    for i, q in enumerate(qs, 1):
        # One correct answer + three distractors, shuffled so the
        # correct letter differs every time.
        options = [q["correct_answer"], q["wrong1"], q["wrong2"], q["wrong3"]]
        random.shuffle(options)
        # zip("ABCD", options) pairs each option with its letter: A), B), C), D)
        lettered = "  " + "\n  ".join(f"{c}) {o}" for c, o in zip("ABCD", options))
        lines.append(f"{i}. {q['question']}\n{lettered}")
    lines.append("Just send me a message like: A, B, A")
    return "\n".join(lines)


def _entertainment_cmd():
    """Suggest a handful of movie/TV/music picks in chat text.

    Uses the local entertainment list - works fully offline.
    """
    picks = entertainment.recommend()
    if not picks:
        return "No entertainment picks yet — keep coming back, more get added over time!"
    lines = ["🍿 Pick of the day:"]
    for p in picks:
        lines.append(f"  • {p['title']} ({p['category']}) — {p['description']}")
    return "\n".join(lines)
