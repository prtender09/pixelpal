"""PixelPal - login screen.

The first card users see when they open the app: a username-or-email box,
a password box, and a Sign in button. Everything is checked locally in
the SQLite database - nothing is sent anywhere.
"""
import tkinter as tk
from src import auth
from src.ui import theme, widgets


class LoginScreen:
    """Builds the login card. `build` lays out every widget and wires up
    the button/keyboard handlers."""

    def build(self, parent, app):
        """Draw the login card into `parent` and wire up its buttons.

        parent is the frame the app gave us to draw in, and app is the
        App object so we can move the user into the main app on success
        (app.enter) or flip to the register card (app.show_auth).
        """
        frame = tk.Frame(parent, bg=theme.BG)
        frame.pack(fill="both", expand=True)

        # The card is centered on screen (relx/rely 0.5 = the middle).
        card = widgets.card(frame)
        card.place(relx=0.5, rely=0.5, anchor="center", width=360)

        widgets.label(card, "PIXELPAL", size=24, weight="bold").pack(anchor="w")
        widgets.label(card, "Welcome back! Sign in to your local account - nothing leaves this PC.",
                      size=9, color=theme.MUTED).pack(anchor="w", pady=(2, 12))

        widgets.label(card, "Username or email", size=9, color=theme.MUTED).pack(anchor="w")
        id_entry = widgets.entry(card)
        id_entry.pack(fill="x", pady=(2, 8))

        widgets.label(card, "Password", size=9, color=theme.MUTED).pack(anchor="w")
        # show="*" means the box hides what's typed with asterisks -
        # the standard way to keep passwords out of sight.
        pw_entry = widgets.entry(card, show="*")
        pw_entry.pack(fill="x", pady=(2, 10))

        # Empty red label, filled in only when something goes wrong.
        err = widgets.label(card, "", size=9, color=theme.DANGER)
        err.pack(anchor="w", pady=(0, 8))

        # What happens when the user taps "Sign in".
        def do_login():
            ident = id_entry.get().strip()
            pw = pw_entry.get()
            # No point hitting the database with an empty box.
            if not ident or not pw:
                err.config(text="Type your username or email above, then your password - you're missing one.")
                return
            res = auth.login(ident, pw)
            if res["ok"]:
                # Success: hand the app the user's info and switch to the
                # main window (dashboard).
                app.enter(res["user"])
            else:
                # Show the friendly error text that auth.login sent back.
                err.config(text=res["error"])

        widgets.button(card, "Sign in", do_login, accent=True).pack(fill="x")
        # Switch to the "create an account" card instead.
        widgets.button(card, "New here? Create an account", lambda: app.show_auth("register")).pack(fill="x", pady=(8, 0))

        # Keyboard shortcuts: pressing Enter at the bottom of the form
        # should sign the user in.
        def go(event):
            if event.keysym == "Return":
                do_login()
        frame.bind("<Return>", go)
        # Enter in the first box jumps to the password box instead of
        # submitting - a nicer typing flow.
        id_entry.bind("<Return>", lambda e: pw_entry.focus())
        pw_entry.bind("<Return>", go)
        # Put the blinking cursor in the first box automatically.
        id_entry.focus()
        return frame
