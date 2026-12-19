"""PixelPal - entertainment screen: movie/TV/music picks + jokes (offline).

Browse saved movie/TV/music suggestions and get a joke on a tap -
everything on this screen works without the AI running.
"""
import tkinter as tk
from src.features import entertainment
from src.ui import theme, widgets


class EntertainmentScreen:
    """Builds the entertainment screen: a category filter, a list of
    picks, and a joke button."""

    def build(self, parent, app):
        """Lay out the entertainment screen inside `parent` and show
        the current picks.

        parent is the content frame; app is the App object (not really
        needed here, but every screen gets it the same way).
        """
        self.app = app
        frame = widgets.scrollable(parent)
        c = frame
        # Make sure starter picks exist before showing anything.
        entertainment.ensure_catalogue()

        widgets.label(c, "Entertainment", size=20, weight="bold").pack(anchor="w")
        widgets.label(c, "Things to watch or listen to, plus a joke whenever you want one.",
                      size=10, color=theme.MUTED).pack(anchor="w", pady=(0, 10))

        flt = tk.Frame(c, bg=theme.BG)
        flt.pack(fill="x", pady=(0, 10))
        widgets.label(flt, "Category:", size=9, color=theme.MUTED).pack(side="left")
        # "all" plus whatever categories actually exist in the database.
        self.cat_var = tk.StringVar(value="all")
        cats = ["all"] + entertainment.categories()
        # widgets.dropdown handles OptionMenu's constructor quirks for us.
        widgets.dropdown(flt, self.cat_var, cats).pack(side="left", padx=6)
        widgets.button(flt, "Show picks", self._render).pack(side="left", padx=4)
        widgets.button(flt, "Tell me a joke", self._joke, accent=True).pack(side="left", padx=4)

        # Big text box where the joke lands - empty until one is told.
        self.joke_box = widgets.label(c, "", size=11, color=theme.TEXT, justify="left", bg=theme.BG)
        self.joke_box.pack(fill="x", pady=(0, 8))

        self.list_box = tk.Frame(c, bg=theme.BG)
        self.list_box.pack(fill="x")
        # Draw the first list of picks right away.
        self._render()
        return frame

    def _render(self):
        """Redraw the list of picks using whatever category is selected.

        Also called from the "Show picks" button after the user picks
        a different category.
        """
        for w in self.list_box.winfo_children():
            w.destroy()
        # "all" means no filter (None).
        cat = None if self.cat_var.get() == "all" else self.cat_var.get()
        picks = entertainment.recommend(category=cat)
        if not picks:
            widgets.label(self.list_box, "Nothing in this category yet - keep checking back, or refresh the picks.",
                          size=10, color=theme.MUTED).pack(anchor="w")
        for p in picks:
            card = widgets.card(self.list_box)
            card.pack(fill="x", pady=4)
            widgets.label(card, f"{p['title']}", size=13, weight="bold").pack(anchor="w")
            # Category shown in small caps, with the blurb underneath.
            tag = p["category"].upper()
            widgets.label(card, f"{tag} · {p.get('description', '')}",
                          size=9, color=theme.ACCENT_2).pack(anchor="w", pady=(2, 0))

    def _joke(self):
        """Tell one random joke in the joke box."""
        self.joke_box.config(text="😄 " + entertainment.joke())
