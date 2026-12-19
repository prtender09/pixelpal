"""PixelPal - settings screen: model selection, about, logout.

Pick which local AI model to use, see whether Ollama is online, and
find the app's about info. Everything stays on this PC.
"""
import webbrowser
import tkinter as tk
from tkinter import messagebox
from src import ollama_handler, config, database
from src.ui import theme, widgets


class SettingsScreen:
    """Builds the settings screen: AI model picker, about card, logout."""

    def build(self, parent, app):
        """Lay out the settings screen inside `parent`.

        parent is the content frame; app is the App object (for the
        signed-in user's id and for logging out).
        """
        self.app = app
        frame = widgets.scrollable(parent)
        c = frame
        widgets.label(c, "Settings", size=20, weight="bold").pack(anchor="w")
        widgets.label(c, "Nothing you change here ever leaves this PC.",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 12))

        # AI model
        ai = widgets.card(c)
        ai.pack(fill="x", pady=(0, 10))
        widgets.label(ai, "Local AI (Ollama)", size=12, weight="bold").pack(anchor="w")
        # Quick check: is Ollama answering on this PC right now?
        # The green/red dot makes the status obvious at a glance.
        widgets.label(ai, f"Endpoint: {config.OLLAMA_URL}   ·   "
                      f"Status: {'🟢 online' if ollama_handler.is_available() else '🔴 offline'}",
                      size=9, color=theme.OK if ollama_handler.is_available() else theme.DANGER).pack(anchor="w", pady=(4, 8))
        widgets.label(ai, "Model:", size=9, color=theme.MUTED).pack(anchor="w")
        # What's actually installed in Ollama; if it's offline, fall
        # back to just the project default so there's still a choice.
        models = ollama_handler.list_models() or [config.DEFAULT_MODEL]
        self.model_var = tk.StringVar(value=config.DEFAULT_MODEL)
        # widgets.dropdown handles OptionMenu's constructor quirks for us.
        menu = widgets.dropdown(ai, self.model_var, models, size=10)
        menu.pack(anchor="w", pady=(2, 8))
        self.model_menu = menu  # keep it so _reload can update it in place
        # Save the picked model as a per-user preference; the chat screen
        # reads it back next time.
        widgets.button(ai, "Save model",
                       lambda: database.set_preference(app.user["id"], "model", self.model_var.get())).pack(anchor="w")
        widgets.button(ai, "Refresh model list",
                       lambda: self._reload(app, ai)).pack(anchor="w", pady=(4, 0))

        # about
        about = widgets.card(c)
        about.pack(fill="x", pady=(0, 10))
        widgets.label(about, f"About {config.APP_NAME}", size=12, weight="bold").pack(anchor="w")
        widgets.label(about, f"v{config.APP_VERSION} · Local AI gaming companion. "
                      "Free, open, no accounts, no cloud.", size=9,
                      color=theme.MUTED, justify="left").pack(anchor="w", pady=(4, 0))
        self.github_button = widgets.button(
            about, "Open PixelPal on GitHub", self._open_github
        )
        self.github_button.pack(anchor="w", pady=(8, 0))

        widgets.button(c, "Log out", lambda: app.logout(),
                       accent=True).pack(anchor="w", pady=(6, 0))
        return frame

    def _open_github(self):
        """Open the project's GitHub page in the user's default browser."""
        try:
            opened = webbrowser.open(config.GITHUB_URL)
        except webbrowser.Error as error:
            messagebox.showerror(
                "Could not open GitHub",
                f"Open this link in your browser:\n{config.GITHUB_URL}\n\n{error}",
            )
            return
        if not opened:
            messagebox.showerror(
                "Could not open GitHub",
                f"Open this link in your browser:\n{config.GITHUB_URL}",
            )

    def _reload(self, app, ai_card):
        """Re-fetch the model list and update the dropdown in place.

        Useful after installing a new model into Ollama - the "Refresh
        model list" button calls this to pick it up without reopening
        the app.
        """
        models = ollama_handler.list_models() or [config.DEFAULT_MODEL]
        # Instead of rebuilding the widget (which would mess up the
        # layout order), clear the old options and re-add the new ones.
        self.model_menu["menu"].delete(0, "end")
        for m in models:
            self.model_menu["menu"].add_command(label=m, command=lambda v=m: self.model_var.set(v))
        # Keep the picker's text matching a model that actually exists.
        if self.model_var.get() not in models:
            self.model_var.set(models[0])
