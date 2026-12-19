"""PixelPal - chat history screen: open or delete saved conversations.

Shows every chat the user has ever started. Each one can be opened in
the chat screen or deleted - everything is local, so deleting here
just removes the row from the SQLite database on this PC.
"""
import tkinter as tk
from src import database
from src.ui import theme, widgets


class HistoryScreen:
    """Builds the chat-history list and wires open/delete buttons per chat."""

    def build(self, parent, app):
        """Lay out the history screen inside `parent`.

        parent is the content frame; app is the App object (for the
        signed-in user and for jumping to the chat screen on "Open").
        """
        self.app = app
        frame = widgets.scrollable(parent)
        c = frame
        widgets.label(c, "Chat history", size=20, weight="bold").pack(anchor="w")
        widgets.label(c, "Every conversation you've had is saved right here, on this PC.",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 12))

        self.list_box = tk.Frame(c, bg=theme.BG)
        self.list_box.pack(fill="x")
        # Draw the initial list.
        self._render()
        return frame

    def _render(self):
        """Redraw the list of saved conversations, newest first.

        Called on first show and again after a delete.
        """
        for w in self.list_box.winfo_children():
            w.destroy()
        convs = database.list_conversations(self.app.user["id"])
        if not convs:
            widgets.label(self.list_box, "No conversations yet - head to the Chat screen and start one!",
                          size=10, color=theme.MUTED).pack(anchor="w")
        for cv in convs:
            card = widgets.card(self.list_box)
            card.pack(fill="x", pady=4)
            widgets.label(card, cv["title"], size=12, weight="bold").pack(anchor="w")
            widgets.label(card, f"Updated {cv['updated_at']}", size=9,
                          color=theme.MUTED).pack(anchor="w")
            row = tk.Frame(card, bg=theme.CARD)
            row.pack(anchor="w", pady=(6, 0))
            # cid=cv["id"] captures this conversation's id for the buttons.
            widgets.button(row, "Open",
                           lambda cid=cv["id"]: self._open(cid)).pack(side="left", padx=(0, 6))
            widgets.button(row, "Delete",
                           lambda cid=cv["id"]: self._delete(cid)).pack(side="left")

    def _open(self, cid):
        """Jump to the chat screen with this conversation loaded."""
        self.app.navigate("chat")
        chat_screen = self.app.get_screen("chat")
        if chat_screen:
            chat_screen._open_conv(cid)

    def _delete(self, cid):
        """Delete a conversation (and all of its messages) and redraw."""
        database.delete_conversation(cid)
        self._render()
