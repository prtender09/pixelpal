"""PixelPal - gaming features: catalogue, recommendations, favourites.

A friendly layer over the database's game tables: it makes sure the
starter catalogue exists, then offers easy ways to find, add, remove
and star games. The Games screen and the /games chat command both use
this file.
"""
from src import database


def ensure_catalogue():
    """Seed the starter catalogue into pixelpal.db on first run (data stays local).

    Safe to call any time: it only adds the built-in starter games when
    the games table is completely empty, so it never overwrites games
    the user has added themselves.
    """
    database.init_db()
    database.seed_games_if_empty()


def recommend(genre=None, platform=None, mode=None, style=None, limit=5):
    """Find games by any mix of filters. Omit a filter to mean 'any'.

    Examples:
        recommend(mode="multiplayer")      -> team/online games
        recommend(style="casual", genre="Sandbox")

    `limit` caps how many are returned (default 5 - enough for a list
    of suggestions without flooding the screen).
    """
    ensure_catalogue()
    games = database.list_games(genre=genre, platform=platform, mode=mode, style=style)
    # slice off just the first `limit` results
    return games[:limit]


def genres():
    """All the genre names currently in the catalogue, as a sorted list.

    Built by looking at every game and collecting its genre, so the
    list always matches what's really there.
    """
    ensure_catalogue()
    conn_games = database.list_games()
    # {g["genre"] for ...} is a set - it throws away duplicates,
    # sorted() turns it back into a tidy list.
    return sorted({g["genre"] for g in conn_games})


def add_game(name, genre, platform="PC", mode="singleplayer", style="casual", description=""):
    """Add a new game to the catalogue. Returns its new number (id).

    Most arguments have sensible defaults, so adding a game only
    really needs a name and a genre.
    """
    ensure_catalogue()
    return database.add_game(name, genre, platform, mode, style, description)


def remove_game(game_id):
    """Delete a game from the catalogue by its number.

    (If the user had starred it, the star disappears too.)
    """
    database.delete_game(game_id)


def toggle_favourite(user_id, game_id):
    """Star / unstar a game. Returns True if it's now a favourite."""
    ensure_catalogue()
    return database.toggle_favourite(user_id, game_id)


def favourites(user_id):
    """The games this user has starred, as a list of game dicts."""
    ensure_catalogue()
    return database.list_favourites(user_id)
