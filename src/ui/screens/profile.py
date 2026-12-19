"""PixelPal - user profile: account info, preferences, account deletion.

The user's own account details, a spot to save a favourite genre
preference, and the "danger zone" for deleting the account entirely.
"""
import tkinter as tk
from src import auth, database
from src.ui import theme, widgets


class ProfileScreen:
    """Builds the profile screen: account card, a preference, and account
    deletion."""

    def build(self, parent, app):
        """Lay out the profile screen inside `parent`.

        parent is the content frame; app is the App object (for the
        signed-in user's details and for logging out after deletion).
        """
        self.app = app
        frame = widgets.scrollable(parent)
        c = frame
        # u is the signed-in user's dict: {"id", "username", "email"}.
        u = app.user

        widgets.label(c, "Profile", size=20, weight="bold").pack(anchor="w")
        widgets.label(c, f"Signed in as {u['username']}", size=12,
                      color=theme.ACCENT).pack(anchor="w", pady=(0, 10))

        # Account details card, laid out label-left / value-right.
        info = widgets.card(c)
        info.pack(fill="x", pady=(0, 12))
        widgets.label(info, "Username", size=9, color=theme.MUTED).grid(row=0, column=0, sticky="w")
        widgets.label(info, u["username"], size=11, bg=theme.CARD).grid(row=0, column=1, sticky="w")
        widgets.label(info, "Email", size=9, color=theme.MUTED).grid(row=1, column=0, sticky="w", pady=(6, 0))
        widgets.label(info, u["email"], size=11, bg=theme.CARD).grid(row=1, column=1, sticky="w", pady=(6, 0))
        widgets.label(info, "Account ID", size=9, color=theme.MUTED).grid(row=2, column=0, sticky="w", pady=(6, 0))
        widgets.label(info, str(u["id"]), size=11, bg=theme.CARD).grid(row=2, column=1, sticky="w", pady=(6, 0))

        # A preference the user can save, e.g. their favourite game genre.
        # It's stored by name ("favorite_genre") so it can be read back
        # anywhere else in the app later.
        widgets.label(c, "Preferences", size=13, weight="bold").pack(anchor="w", pady=(0, 6))
        pref = widgets.card(c)
        pref.pack(fill="x")
        self.fav_genre_var = tk.StringVar()
        widgets.label(pref, "Favourite genre", size=9, color=theme.MUTED).pack(anchor="w")
        e = widgets.entry(pref)
        e.pack(fill="x", pady=(2, 8))
        # Pre-fill with whatever was saved before ("" if nothing yet).
        e.insert(0, auth.get_prefs(u["id"]).get("favorite_genre", ""))
        widgets.button(pref, "Save preference",
                       lambda: auth.set_pref(u["id"], "favorite_genre", e.get().strip())).pack(anchor="w")

        # The scary one: deleting the account. It's deliberately far
        # down, in red, with a warning and a confirm dialog before
        # anything is actually removed.
        widgets.label(c, "Danger zone", size=13, weight="bold", color=theme.DANGER).pack(anchor="w", pady=(20, 6))
        danger = widgets.card(c)
        danger.pack(fill="x")
        widgets.label(danger, "Deleting your account removes your chats, favourites "
                              "and scores from this PC. This cannot be undone.",
                      size=9, color=theme.MUTED, justify="left").pack(anchor="w")
        widgets.button(danger, "Delete my account", self._delete, ).pack(anchor="w", pady=(8, 0))
        return frame

    def _delete(self):
        """Ask for confirmation, then really remove the account and sign out."""
        from tkinter import messagebox
        # askyesno pops up the yes/no dialog; only proceed on "yes".
        if messagebox.askyesno(
            "Delete account",
            "Permanently delete this account and ALL its data "
            "(chats, favourites, quiz scores) from this PC?\n\nThis cannot be undone.",
            icon="warning"):
            auth.delete_account(self.app.user["id"])
            # Back to the login screen - the account no longer exists.
            self.app.logout()
