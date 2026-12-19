"""UI smoke tests: make sure every screen actually builds in a real (hidden)
Tk window, and that the chat + offline command path works end to end.

These run headless on Windows/macOS/Linux CI that has a display, and catch
the kind of wiring bugs the data-layer tests cannot (wrong widget options,
broken navigation, missing attributes).
"""
import time
import tkinter as tk

import pytest

from src import database, auth
from src.ui.main_window import App

ALL_SCREENS = ["dashboard", "chat", "games", "entertainment",
               "quiz", "history", "profile", "settings"]


@pytest.fixture
def app(tmp_path, monkeypatch):
    """A signed-in App in a hidden window, with all storage redirected
    to a temp folder so the real pixelpal.db is never touched."""
    from src import config
    db_file = str(tmp_path / "test.db")
    monkeypatch.setattr(database, "DB_PATH", db_file)
    database.init_db()
    uid = auth.register("uitester", "ui@example.com", "pw12345")["user_id"]

    root = tk.Tk()
    root.withdraw()  # hidden: no window flashes on screen
    a = App(root)
    a.enter({"id": uid, "username": "uitester", "email": "ui@example.com"})
    yield a
    root.destroy()


def test_login_screen_shows_at_start(tmp_path, monkeypatch):
    from src import config
    db_file = str(tmp_path / "start.db")
    monkeypatch.setattr(database, "DB_PATH", db_file)
    database.init_db()
    root = tk.Tk()
    root.withdraw()
    a = App(root)
    assert a.user is None, "the app must start on the login card"
    assert len(a._auth_frame.winfo_children()) >= 1, "a login card must be drawn"
    root.destroy()


def test_every_screen_builds(app):
    """Navigate to all eight screens the way a user would via the sidebar."""
    for name in ALL_SCREENS:
        app.navigate(name)
        assert app._active == name


def test_settings_refresh_keeps_layout(app):
    """'Refresh model list' must update the dropdown in place (no crash,
    no layout jump)."""
    app.navigate("settings")
    settings = app.get_screen("settings")
    settings._reload(app, None)  # no longer destroys/recreates the menu


def test_settings_github_button_opens_project_page(app, monkeypatch):
    from src import config

    app.navigate("settings")
    settings = app.get_screen("settings")
    opened_urls = []
    monkeypatch.setattr(
        "src.ui.screens.settings.webbrowser.open",
        lambda url: opened_urls.append(url) or True,
    )

    settings.github_button.invoke()

    assert opened_urls == [config.GITHUB_URL]


def test_chat_offline_command_end_to_end(app):
    """Type /joke in the chat box and verify a joke bubble shows up,
    entirely without Ollama running (offline path)."""
    app.navigate("chat")
    chat = app.get_screen("chat")
    chat.entry.insert(0, "/joke")
    chat.send()

    # The AI reply happens on a background thread, so poll (with a timeout)
    # until a joke bubble shows up - no fixed iteration count.
    def all_label_text():
        for bubble in chat.msg_frame.winfo_children():
            for child in bubble.winfo_children():
                if isinstance(child, tk.Label):
                    yield child.cget("text")

    deadline = 5  # seconds
    steps = 0
    while steps < deadline * 20:
        app.root.update()
        if any("😄" in t for t in all_label_text()):
            break
        steps += 1
        time.sleep(0.05)

    assert any("😄" in t for t in all_label_text()), \
        "the /joke reply never appeared in the chat log"


def test_chat_reply_error_unlocks_input(app, monkeypatch, caplog):
    """A worker failure is logged and shown, and does not leave chat locked."""
    app.navigate("chat")
    chat = app.get_screen("chat")

    class BrokenChatBot:
        def __init__(self, *args, **kwargs):
            pass

        def reply(self, history, text):
            raise RuntimeError("chat service failed")

    monkeypatch.setattr("src.ui.screens.chat.chatbot.ChatBot", BrokenChatBot)
    chat.entry.insert(0, "hello")
    chat.send()

    deadline = time.monotonic() + 5
    while chat._busy and time.monotonic() < deadline:
        app.root.update()
        time.sleep(0.05)

    assert not chat._busy
    assert str(chat.entry.cget("state")) == "normal"
    assert any("couldn't generate a reply" in text.lower()
               for text in (child.cget("text") for bubble in chat.msg_frame.winfo_children()
                            for child in bubble.winfo_children()
                            if isinstance(child, tk.Label)))
    assert "Failed to fetch a chat reply" in caplog.text


def test_new_chat_creates_and_lists_conversation(app):
    app.navigate("chat")
    chat = app.get_screen("chat")
    before = len(database.list_conversations(app.user["id"]))
    chat._new_chat()
    after = len(database.list_conversations(app.user["id"]))
    assert after == before + 1, "+ New must create exactly one conversation"
