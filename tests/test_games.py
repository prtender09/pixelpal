"""Tests for gaming features (Phase 7)."""
from src import auth
from src.features import games


def _uid():
    return auth.register("gamer", "gamer@example.com", "pw12345")["user_id"]


def test_catalogue_seeded_and_listed():
    games.ensure_catalogue()
    all_games = games.recommend(limit=50)
    names = {g["name"] for g in all_games}
    assert "Minecraft" in names and "Hollow Knight" in names


def test_recommend_by_mode():
    multi = games.recommend(mode="multiplayer")
    assert multi
    assert all(g["mode"] == "multiplayer" for g in multi)


def test_recommend_by_style_casual():
    casual = games.recommend(style="casual")
    assert casual
    assert all(g["style"] == "casual" for g in casual)


def test_genres_listed():
    genres_list = games.genres()
    assert "RPG" in genres_list and "Sandbox" in genres_list


def test_add_and_remove_game():
    uid = _uid()
    gid = games.add_game("My Custom Game", "Puzzle", description="A test game.")
    found = [g for g in games.recommend(genre="Puzzle", limit=50) if g["name"] == "My Custom Game"]
    assert found and found[0]["id"] == gid
    games.remove_game(gid)
    assert not [g for g in games.recommend(genre="Puzzle", limit=50) if g["id"] == gid]


def test_favourite_toggle():
    uid = _uid()
    gid = games.recommend()[0]["id"]
    assert games.toggle_favourite(uid, gid) is True
    assert len(games.favourites(uid)) == 1
    assert games.toggle_favourite(uid, gid) is False
    assert games.favourites(uid) == []
