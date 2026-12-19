"""PixelPal - entertainment features: jokes, movie/TV/music suggestions, categories.

Used by the Entertainment screen and the /entertainment + /joke chat
commands. Everything here works fully offline - no AI required.
"""
import random
from src import database

# Original joke bank - no licensing issues, works fully offline.
# Jokes are written for PixelPal, so there's nothing to credit or license.
JOKE_BANK = [
    "Why did the gamer refuse to play at night? The lag was too... personal.",
    "I told my PC it needs a restart. It said, 'so do I' — we've been out of sync ever since.",
    "How does a programmer relax? By pressing Ctrl+C and Ctrl+C again.",
    "Why do players sit so close to the screen? Because they're afraid of the boss fight losing resolution.",
    "I asked my character for a high-five. He said, 'can't, I'm mid-combo.'",
    "Why was the save file sad? It felt overwritten and unread.",
    "I'm not saying my load times are slow, but my coffee's gone cold three times.",
    "What did the controller say to the other? 'You've got to be pulling my buttons.'",
]


def joke():
    """Return one random joke. No internet required.

    `random.choice` picks any single item from the list at random, so
    each tap can land on a different joke.
    """
    return random.choice(JOKE_BANK)


def ensure_catalogue():
    """Make sure the starter entertainment picks are in the database.

    Like the games, this only adds the built-in list when the table is
    empty - it never clobbers picks the user has added by hand.
    """
    database.init_db()
    database.seed_entertainment_if_empty()


def recommend(category=None):
    """Suggest a few titles. category in {'movie','tv','music'} or None for any.

    Returns up to 5 picks so the screen shows a short, digestible list
    instead of the entire catalogue.
    """
    ensure_catalogue()
    items = database.list_entertainment(category)
    return items[:5]


def categories():
    """The distinct entertainment categories that exist (e.g. ['movie', 'music', 'tv']),
    sorted, used to fill the category picker in the UI."""
    ensure_catalogue()
    items = database.list_entertainment()
    # A set collects each category once, no matter how many titles use it.
    return sorted({i["category"] for i in items})
