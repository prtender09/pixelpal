"""Tests for the authentication layer (Phase 3)."""
from src import auth


def test_register_login_logout_roundtrip():
    reg = auth.register("nova", "nova@example.com", "secret123")
    assert reg["ok"] is True

    login = auth.login("nova", "secret123")
    assert login["ok"] is True
    user = login["user"]
    assert user["username"] == "nova"
    assert user["email"] == "nova@example.com"


def test_login_by_email():
    auth.register("zoe", "zoe@example.com", "pw12345")
    login = auth.login("zoe@example.com", "pw12345")
    assert login["ok"] is True


def test_wrong_password_rejected():
    auth.register("max", "max@example.com", "pw12345")
    login = auth.login("max", "nope")
    assert login["ok"] is False
    assert "Incorrect password" in login["error"]


def test_unknown_user_rejected():
    login = auth.login("ghost", "anything")
    assert login["ok"] is False


def test_duplicate_username_or_email_rejected():
    assert auth.register("dupe", "dupe@example.com", "pw12345")["ok"] is True
    again_username = auth.register("dupe", "other@example.com", "pw12345")
    again_email = auth.register("other", "dupe@example.com", "pw12345")
    assert again_username["ok"] is False
    assert again_email["ok"] is False


def test_validation_rules():
    assert auth.register("ab", "short@example.com", "pw12345")["ok"] is False          # username too short
    assert auth.register("sam", "not-an-email", "pw12345")["ok"] is False             # bad email
    assert auth.register("sam", "sam@example.com", "abc")["ok"] is False              # password too short


def test_password_never_stored_in_plain_text():
    from src import database
    uid = auth.register("hashy", "h@example.com", "hunter2")["user_id"]
    row = database.get_user_by_id(uid)
    assert row is not None
    assert "hunter2" not in (row["username"] + row["email"])
    # The stored hash must not equal the raw password.
    conn = database.get_connection()
    stored = conn.execute("SELECT password_hash FROM users WHERE id=?", (uid,)).fetchone()
    conn.close()
    assert stored["password_hash"] != "hunter2"


def test_delete_account_removes_user():
    uid = auth.register("temp", "temp@example.com", "pw12345")["user_id"]
    auth.delete_account(uid)
    assert auth.get_profile(uid) is None
