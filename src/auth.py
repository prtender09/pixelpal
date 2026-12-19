"""PixelPal - authentication & profile helpers.

Thin, easy-to-test layer on top of src/database.py: it gives the UI
screen-friendly ways to sign up, sign in, read a profile and manage
preferences. Passwords are never stored in plain text: PBKDF2-HMAC-SHA256
(a slow, deliberately hard-to-guess scrambling method) with 100,000 rounds
and a random per-user salt. Everything lives in the local pixelpal.db -
no servers, no accounts online.
"""
from src import database


def _ensure_db():
    """Create pixelpal.db and its tables on first use.

    Safe to call every time - if the tables already exist, nothing changes.
    """
    database.init_db()


def register(username, email, password):
    """Create a new account.

    Args: username, email and password are the values the user typed.
    Returns {"ok": True, "user_id": ...} on success, or
    {"ok": False, "error": "..."} when something is wrong.
    """
    _ensure_db()
    return database.register_user(username, email, password)


def login(username_or_email, password):
    """Check the credentials.

    Args: username_or_email is the user's username OR their email (either works),
    and password is what they typed.
    Returns {"ok": True, "user": {...}} when they match, otherwise
    {"ok": False, "error": "..."}.
    """
    _ensure_db()
    return database.authenticate_user(username_or_email, password)


def get_profile(user_id):
    """Look up one account by its id.

    Returns the user's row as a dict (id, username, email, created_at),
    or None if no such user exists.
    """
    return database.get_user_by_id(user_id)


def delete_account(user_id):
    """Remove the account and everything that belongs to it.

    Chats, favourites and quiz scores go away with it - deleting the user
    automatically cleans up all their other rows, so nothing is left behind.
    """
    database.delete_user(user_id)


def get_prefs(user_id):
    """Get all the stored preferences for one user, as a dict.

    For example {"favorite_genre": "RPG", "model": "llama3.2:1b"}.
    """
    return database.get_all_preferences(user_id)


def set_pref(user_id, key, value):
    """Save one preference. If that setting was saved before, it gets
    replaced with the new value; otherwise it is added.

    Args: user_id is whose setting it is, key is the setting's name
    (e.g. "favorite_genre"), value is the new setting (kept as text).
    """
    database.set_preference(user_id, key, value)
