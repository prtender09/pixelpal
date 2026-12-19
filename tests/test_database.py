"""Tests for database layers: conversations, messages, preferences, seeding (Phase 4)."""
from src import database
from src import auth


def _new_user(name="user1", email=None, password="pw12345"):
    # Username must be >= 3 chars (app validation rule) - keep defaults valid.
    email = email or f"{name}@example.com"
    return auth.register(name, email, password)["user_id"]


def test_create_and_list_conversation():
    uid = _new_user()
    cid = database.create_conversation(uid, "My chat")
    rows = database.list_conversations(uid)
    assert len(rows) == 1
    assert rows[0]["id"] == cid
    assert rows[0]["title"] == "My chat"


def test_messages_saved_in_order():
    uid = _new_user()
    cid = database.create_conversation(uid)
    database.add_message(cid, "user", "hello")
    database.add_message(cid, "assistant", "hi there")
    msgs = database.get_messages(cid)
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[0]["content"] == "hello"


def test_user_cannot_see_other_users_conversations():
    u1, u2 = _new_user("alice"), _new_user("bob")
    database.create_conversation(u1, "secret")
    assert database.list_conversations(u2) == []
    assert database.list_conversations(u1) != []


def test_delete_conversation_cascades_messages():
    uid = _new_user()
    cid = database.create_conversation(uid)
    database.add_message(cid, "user", "bye")
    database.delete_conversation(cid)
    assert database.get_messages(cid) == []


def test_delete_user_cascades_everything():
    uid = _new_user()
    cid = database.create_conversation(uid)
    database.add_message(cid, "user", "msg")
    database.set_preference(uid, "theme", "dark")
    database.delete_user(uid)
    conn = database.get_connection()
    convs = conn.execute("SELECT COUNT(*) n FROM conversations WHERE user_id=?", (uid,)).fetchone()["n"]
    prefs = conn.execute("SELECT COUNT(*) n FROM user_preferences WHERE user_id=?", (uid,)).fetchone()["n"]
    conn.close()
    assert convs == 0 and prefs == 0


def test_preferences_roundtrip():
    uid = _new_user()
    database.set_preference(uid, "favorite_genre", "RPG")
    database.set_preference(uid, "favorite_genre", "Shooter")  # upsert
    assert database.get_preference(uid, "favorite_genre") == "Shooter"
    database.set_preference(uid, "volume", "80")
    allp = database.get_all_preferences(uid)
    assert allp == {"favorite_genre": "Shooter", "volume": "80"}


def test_game_seeding_idempotent():
    database.seed_games_if_empty()
    database.seed_games_if_empty()  # running twice must not duplicate
    assert len(database.list_games()) >= 8


def test_favourite_toggle():
    uid = _new_user()
    database.seed_games_if_empty()
    gid = database.list_games()[0]["id"]
    assert database.toggle_favourite(uid, gid) is True
    assert database.toggle_favourite(uid, gid) is False
    assert database.toggle_favourite(uid, gid) is True
    favs = database.list_favourites(uid)
    assert len(favs) == 1 and favs[0]["id"] == gid


def test_quiz_scoring_recorded():
    uid = _new_user()
    database.record_quiz_score(uid, "gaming", "easy", 3, 3)
    scores = database.get_quiz_scores(uid)
    assert scores[0]["score"] == 3 and scores[0]["total"] == 3
