"""PixelPal - dashboard: overview cards + quick actions.

The first screen users land on when they sign in. It greets them by
name, shows a few quick stats, and gives one-tap shortcuts to the main
features.
"""
import tkinter as tk
from src import database
from src.ui import theme, widgets


class DashboardScreen:
    """Draws the dashboard and wires its quick-action buttons to the app's
    navigation."""

    def build(self, parent, app):
        """Fill `parent` with the dashboard's widgets.

        parent is the content frame the app hands to every screen;
        app is the App object (used to look up the signed-in user and
        to jump between screens).
        """
        frame = widgets.scrollable(parent)  # scrollable in case the window is small
        c = frame

        # Personalised greeting - app.user holds the signed-in user's dict.
        widgets.label(c, f"Welcome back, {app.user['username']}", size=22, weight="bold").pack(anchor="w")
        widgets.label(c, "Your local gaming & entertainment companion.",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 16))

        # stat tiles: three small cards across the top with live counts
        stats = tk.Frame(c, bg=theme.BG)
        stats.pack(fill="x")
        # Count the signed-in user's saved chats and starred games.
        convs = len(database.list_conversations(app.user["id"]))
        favs = len(database.list_favourites(app.user["id"]))
        self._tile(stats, "Chats", str(convs), theme.ACCENT)
        self._tile(stats, "Favourite games", str(favs), theme.ACCENT_2)
        # Static tile: just tells where the AI lives (Ollama on this PC).
        self._tile(stats, "AI status", "Ollama" , theme.OK)

        widgets.label(c, "Quick actions", size=13, weight="bold").pack(anchor="w", pady=(20, 8))
        grid = tk.Frame(c, bg=theme.BG)
        grid.pack(fill="x")
        # Two columns of shortcut cards, each jumping to another screen.
        for i, (label, action) in enumerate([
            ("Chat with PixelPal", "chat"),
            ("Game recommendations", "games"),
            ("Play a quiz", "quiz"),
            ("Entertainment picks", "entertainment"),
        ]):
            card = widgets.card(grid)
            # Lay the cards out two at a time, row by row.
            card.grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8)
            widgets.label(card, label, size=12, weight="bold").pack(anchor="w")
            widgets.label(card, "Tap to open", size=9, color=theme.MUTED).pack(anchor="w")
            # a=action captures this loop's value so each button opens
            # its own screen (a common lambda gotcha).
            widgets.button(card, "Open", lambda a=action: app.navigate(a)).pack(anchor="w", pady=(10, 0))
        # Make both grid columns share the available width equally.
        grid.columnconfigure(0, weight=1); grid.columnconfigure(1, weight=1)
        return frame

    def _tile(self, parent, title, value, color):
        """One stat card: a small label on top, a big colored number below.

        Placed side by side by the caller packing it with side="left".
        """
        card = widgets.card(parent)
        card.pack(side="left", fill="x", expand=True, padx=(0, 8))
        widgets.label(card, title, size=9, color=theme.MUTED).pack(anchor="w")
        widgets.label(card, value, size=20, weight="bold", color=color).pack(anchor="w")
