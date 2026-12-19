"""PixelPal - registration screen.

The "create an account" card. All new accounts are stored only in the
local SQLite database on this PC - no email verification, no servers,
no data leaves the machine.
"""
import tkinter as tk
from src import auth
from src.ui import theme, widgets


class RegisterScreen:
    """Builds the register card. `build` lays out the fields and wires
    up the button."""

    def build(self, parent, app):
        """Draw the register card into `parent` and wire up its button.

        parent is the frame to draw in; app is the App object, used to
        let the user straight into the main app on success.
        """
        frame = tk.Frame(parent, bg=theme.BG)
        frame.pack(fill="both", expand=True)

        card = widgets.card(frame)
        card.place(relx=0.5, rely=0.5, anchor="center", width=380)

        widgets.label(card, "Create your account", size=20, weight="bold").pack(anchor="w")
        widgets.label(card, "Everything is stored on this PC only. No servers, no email check.",
                      size=9, color=theme.MUTED).pack(anchor="w", pady=(2, 12))

        # Little helper: add a prompt label above an entry box and hand
        # back the box, so the fields below stay uniform.
        def add_field(prompt):
            widgets.label(card, prompt, size=9, color=theme.MUTED).pack(anchor="w")
            return widgets.entry(card)

        username = add_field("Pick a username (at least 3 characters)")
        username.pack(fill="x", pady=(2, 8))
        email = add_field("Email (so you can sign in with it later)")
        email.pack(fill="x", pady=(2, 8))
        password = add_field("Pick a password (at least 6 characters)")
        # show="*" masks the password as dots/asterisks.
        password = widgets.entry(card, show="*")
        password.pack(fill="x", pady=(2, 8))
        confirm = add_field("Type that password again")
        confirm = widgets.entry(card, show="*")
        confirm.pack(fill="x", pady=(2, 10))

        # Empty red label, only filled in when something goes wrong.
        err = widgets.label(card, "", size=9, color=theme.DANGER)
        err.pack(anchor="w")

        # What happens when the user taps "Create account".
        def do_register():
            # .get() reads each box; .strip() removes stray spaces.
            u, e, p, p2 = (x.get().strip() for x in (username, email, password, confirm))
            if p != p2:
                err.config(text="Those two passwords don't match - let's try that last one again.")
                return
            res = auth.register(u, e, p)
            if res["ok"]:
                # Success: sign the user straight into the app.
                app.enter({"id": res["user_id"], "username": u, "email": e})
            else:
                err.config(text=res["error"])

        widgets.button(card, "Create account", do_register, accent=True).pack(fill="x")
        # Switch back to the login card instead.
        widgets.button(card, "Already have an account? Sign in",
                       lambda: app.show_auth("login")).pack(fill="x", pady=(8, 0))
        username.focus()  # blinking cursor starts in the first box
        return frame
