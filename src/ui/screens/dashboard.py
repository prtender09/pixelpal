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
        frame, c = widgets.scrollable(parent)  # scrollable in case the window is small

        # Personalised greeting - app.user holds the signed-in user's dict.
        widgets.label(c, f"Welcome back, {app.user['username']}", size=22, weight="bold").pack(anchor="w")
        widgets.label(c, "Your local gaming & entertainment companion.",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 16))

        # stat tiles: three vibrant cards across the top with live counts
        stats = tk.Frame(c, bg=theme.BG)
        stats.pack(fill="x")
        # Count the signed-in user's saved chats and starred games.
        convs = len(database.list_conversations(app.user["id"]))
        favs = len(database.list_favourites(app.user["id"]))
        self._tile(stats, "Chats", str(convs), theme.ACCENT)
        self._tile(stats, "Favourite games", str(favs), theme.ACCENT_2)
        # AI status tile
        self._tile(stats, "AI status", "Ready" , theme.SUCCESS)

        widgets.label(c, "Quick actions", size=13, weight="bold").pack(anchor="w", pady=(20, 8))
        grid = tk.Frame(c, bg=theme.BG)
        grid.pack(fill="x")
        # Two columns of shortcut cards, each jumping to another screen.
        actions = [
            ("Chat with PixelPal", "chat", "💬", "Start a conversation"),
            ("Game recommendations", "games", "🎮", "Discover new games"),
            ("Play a quiz", "quiz", "🧠", "Test your knowledge"),
            ("Entertainment picks", "entertainment", "🍿", "Movies, shows & music"),
        ]
        for i, (label, action, icon, desc) in enumerate(actions):
            card = widgets.card(grid)
            card.grid(row=i // 2, column=i % 2, sticky="nsew", padx=12, pady=12)
            # Icon + title
            header = tk.Frame(card, bg=theme.CARD)
            header.pack(fill="x", pady=(0, 8))
            widgets.label(header, icon, size=24, bg=theme.CARD).pack(side="left")
            widgets.label(header, label, size=14, weight="bold", bg=theme.CARD).pack(side="left", padx=(8, 0))
            widgets.label(card, desc, size=10, color=theme.TEXT_DIM, bg=theme.CARD).pack(anchor="w")
            widgets.button(card, "Open", lambda a=action: app.navigate(a), variant="primary").pack(anchor="w", pady=(10, 0))
        grid.columnconfigure(0, weight=1); grid.columnconfigure(1, weight=1)
        return frame

    def _tile(self, parent, title, value, color):
        """One stat card: a small label on top, a big colored number below."""
        card = widgets.card(parent)
        card.pack(side="left", fill="x", expand=True, padx=(0, 8))
        # Color accent bar at top
        accent_bar = tk.Frame(card, bg=color, height=3)
        accent_bar.pack(fill="x", padx=0, pady=(0, 8))
        widgets.label(card, title, size=9, color=theme.TEXT_DIM).pack(anchor="w")
        widgets.label(card, value, size=24, weight="bold", color=color).pack(anchor="w")
