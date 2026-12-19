"""PixelPal - gaming screen: recommendations, filters, add/remove, favourites.

This screen shows the local game catalogue: filter it, add your own
games, star the ones you love, and remove ones you don't need anymore.
"""
import tkinter as tk
from src.features import games
from src.ui import theme, widgets


class GamingScreen:
    """Builds the gaming screen and keeps its filters/cards in sync with
    the database whenever anything changes."""

    def build(self, parent, app):
        """Lay out the gaming screen inside `parent`.

        parent is the content frame; app is the App object (for the
        signed-in user and for jumping to the Settings dialog's parent
        window).
        """
        self.app = app
        frame = widgets.scrollable(parent)
        c = frame
        # Make sure the starter catalogue exists before showing anything.
        games.ensure_catalogue()

        widgets.label(c, "Gaming", size=20, weight="bold").pack(anchor="w")
        widgets.label(c, "Here's what I think you might like - all from your local catalogue.",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 10))

        # filter row
        flt = tk.Frame(c, bg=theme.BG)
        flt.pack(fill="x", pady=(0, 10))
        # The two dropdowns remember what's picked in a StringVar, which
        # _render() reads each time the filter is applied.
        self.mode_var = tk.StringVar(value="any")
        self.style_var = tk.StringVar(value="any")
        widgets.label(flt, "Mode:", size=9, color=theme.MUTED).pack(side="left")
        self._combobox(flt, self.mode_var, ["any", "singleplayer", "multiplayer"]).pack(side="left", padx=(4, 12))
        widgets.label(flt, "Style:", size=9, color=theme.MUTED).pack(side="left")
        self._combobox(flt, self.style_var, ["any", "casual", "competitive", "story"]).pack(side="left", padx=(4, 12))
        widgets.button(flt, "Filter", self._render).pack(side="left", padx=4)
        widgets.button(flt, "+ Add a game", self._add_form).pack(side="left", padx=4)

        # favourites strip
        widgets.label(c, "★ Your favourites", size=12, weight="bold").pack(anchor="w")
        self.fav_box = tk.Frame(c, bg=theme.BG)
        self.fav_box.pack(fill="x", pady=(0, 10))

        # catalogue grid
        self.grid_box = tk.Frame(c, bg=theme.BG)
        self.grid_box.pack(fill="x")
        # Draw the initial list from whatever filters are set.
        self._render()
        return frame

    def _combobox(self, parent, var, values):
        """A themed dropdown menu wired to `var`, showing one of `values`.

        Tk has no nice modern combobox, so OptionMenu is the closest
        built-in - it stores the picked text in the StringVar.
        """
        # widgets.dropdown handles OptionMenu's constructor quirks for us.
        return widgets.dropdown(parent, var, values, size=9)

    def _render(self):
        """Rebuild the game grid and the favourites strip from scratch.

        Called after filtering, starring, adding or removing a game -
        the simplest way to keep the screen in sync with the database.
        """
        # Wipe both areas before redrawing.
        for w in self.grid_box.winfo_children():
            w.destroy()
        for w in self.fav_box.winfo_children():
            w.destroy()
        # "any" in a dropdown means "no filter" - convert it to None
        # (None = don't care) for the query.
        mode = None if self.mode_var.get() == "any" else self.mode_var.get()
        style = None if self.style_var.get() == "any" else self.style_var.get()
        hits = games.recommend(mode=mode, style=style, limit=50)
        # A set of the starred game ids, so each card can check in
        # one fast step whether it's a favourite.
        self._fav_ids = {f["id"] for f in games.favourites(self.app.user["id"])}
        if not hits:
            widgets.label(self.grid_box, "Nothing matches those filters yet - try another, or add a game yourself!",
                          size=10, color=theme.MUTED).pack(anchor="w")
        for i, g in enumerate(hits):
            self._game_card(self.grid_box, g, i)
        # The favourites strip shows the starred games that match no
        # filter, so it works even when the main grid is filtered empty.
        favs = [g for g in games.recommend(limit=50) if g["id"] in self._fav_ids]
        if favs:
            for f in favs:
                self._fav_chip(self.fav_box, f)
        else:
            widgets.label(self.fav_box, "No favourites yet - tap ★ on a game below to keep it here.",
                          size=9, color=theme.MUTED).pack(anchor="w")

    def _game_card(self, parent, g, i):
        """One card for a single game: name, star, details, star/remove buttons.

        i is the card's position so the grid lays them out two per row.
        """
        card = widgets.card(parent)
        card.grid(row=i % 2, column=i // 2, sticky="nsew", padx=8, pady=8)
        widgets.label(card, f"{g['name']}", size=12, weight="bold").grid(row=0, column=0, sticky="w")
        is_fav = g["id"] in self._fav_ids
        # Filled ★ (green) when starred, empty ☆ otherwise.
        star = widgets.label(card, "★" if is_fav else "☆", size=14,
                             color=theme.OK if is_fav else theme.MUTED, bg=theme.CARD)
        star.grid(row=0, column=1, sticky="e")
        widgets.label(card, f"{g['genre']} · {g['mode']} · {g['style']}",
                      size=9, color=theme.ACCENT, bg=theme.CARD).grid(row=1, column=0, sticky="w", pady=(4, 0))
        widgets.label(card, g.get("description", ""), size=9, color=theme.MUTED,
                      bg=theme.CARD, justify="left").grid(row=2, column=0, sticky="w", pady=(2, 6))
        # A little row at the bottom of the card holding the two action buttons.
        row = tk.Frame(card, bg=theme.CARD)
        row.grid(row=3, column=0, columnspan=2, sticky="w")
        # gid=g["id"] captures this card's game id for the button.
        widgets.button(row, "Star", lambda gid=g["id"]: self._toggle_fav(gid, star)).pack(side="left", padx=(0, 6))
        widgets.button(row, "Remove", lambda gid=g["id"]: self._remove(gid)).pack(side="left")
        # Split the two columns evenly so cards stay the same width.
        parent.master.grid_columnconfigure(0, weight=1); parent.master.grid_columnconfigure(1, weight=1)

    def _fav_chip(self, parent, g):
        """One small '★ name' chip for the favourites strip."""
        chip = widgets.card(parent)
        chip.pack(side="left", fill="x", expand=True, padx=(0, 8))
        widgets.label(chip, f"★ {g['name']}", size=10, color=theme.OK).pack(anchor="w")

    def _toggle_fav(self, gid, star_widget):
        """Star or unstar a game, then flip its star and redraw the screen."""
        now_fav = games.toggle_favourite(self.app.user["id"], gid)
        star_widget.config(text="★" if now_fav else "☆")
        self._render()

    def _remove(self, gid):
        """Delete a game and redraw the screen without it."""
        games.remove_game(gid)
        self._render()

    def _add_form(self):
        """Pop up a small dialog to add a new game to the catalogue."""
        dlg = tk.Toplevel(self.app.root)
        dlg.title("Add a game")
        dlg.configure(bg=theme.BG)
        dlg.geometry("320x340")
        widgets.label(dlg, "Name *", size=9, color=theme.MUTED).pack(anchor="w", padx=14, pady=(14, 0))
        name = widgets.entry(dlg); name.pack(fill="x", padx=14)
        widgets.label(dlg, "Genre *", size=9, color=theme.MUTED).pack(anchor="w", padx=14)
        genre = widgets.entry(dlg); genre.pack(fill="x", padx=14)
        widgets.label(dlg, "Description", size=9, color=theme.MUTED).pack(anchor="w", padx=14)
        desc = widgets.entry(dlg); desc.pack(fill="x", padx=14)
        widgets.label(dlg, "Mode", size=9, color=theme.MUTED).pack(anchor="w", padx=14)
        mode = self._combobox(dlg, tk.StringVar(value="singleplayer"),
                              ["singleplayer", "multiplayer"]); mode.pack(fill="x", padx=14)

        # What happens when the user taps Save.
        def save():
            n, g_, d = name.get().strip(), genre.get().strip(), desc.get().strip()
            # Name and genre are the only two required fields.
            if not n or not g_:
                widgets.label(dlg, "I just need a name and a genre - the rest is optional.",
                              size=9, color=theme.DANGER).pack(anchor="w", padx=14, pady=(4, 0))
                return
            # The defaults fill in platform (PC) and style (casual).
            games.add_game(n, g_, mode.get(), description=d)
            dlg.destroy()
            self._render()
        widgets.button(dlg, "Save", save, accent=True).pack(pady=14)
        name.focus()
