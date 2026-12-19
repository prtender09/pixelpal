"""PixelPal - reusable UI widgets: flat 'rounded' buttons, cards, spinner.

Every screen in the app is built out of these little building blocks, so
the whole app looks and feels the same. If you change a color or padding
here, it updates everywhere at once.
"""
import tkinter as tk
from src.ui import theme


def scrollable(parent):
    """A frame containing a canvas + inner content frame that scrolls when its
    content is taller than the window. Returns (outer_frame, content_frame).

    The outer_frame contains the canvas+scrollbar and should be packed/gridded
    by the caller. Build your screen's widgets inside the content_frame.
    """
    outer = tk.Frame(parent, bg=theme.BG)
    canvas = tk.Canvas(outer, bg=theme.BG, highlightthickness=0, bd=0)
    vsb = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    content = tk.Frame(canvas, bg=theme.BG)

    def _on_content_configure(e):
        canvas.configure(scrollregion=canvas.bbox("all"))
    content.bind("<Configure>", _on_content_configure)

    canvas.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=vsb.set)

    # Put the content frame "on top of" the canvas, anchored top-left.
    window = canvas.create_window((0, 0), window=content, anchor="nw")
    # Keep the content exactly as wide as the visible area (no horizontal scroll).
    def _on_canvas_configure(e):
        canvas.itemconfigure(window, width=e.width)
    canvas.bind("<Configure>", _on_canvas_configure)

    # Initial scrollregion setup
    outer.after_idle(lambda: canvas.configure(scrollregion=canvas.bbox("all")))

    return outer, content


def button(parent, text, command, accent=False, width=None, variant="primary"):
    """A flat, modern-looking button with multiple variants.

    Args:
        parent: where it goes
        text: what it says
        command: function to run when clicked
        accent: if True, uses the vibrant accent color (primary action)
        width: optional fixed width
        variant: "primary" (purple), "secondary" (card), "success" (green), "danger" (red), "ghost" (transparent)
    """
    fg = theme.TEXT
    if variant == "primary" or accent:
        bg = theme.ACCENT
        active_bg = theme.ACCENT_GLOW
    elif variant == "success":
        bg = theme.SUCCESS
        active_bg = "#16a34a"
    elif variant == "danger":
        bg = theme.DANGER
        active_bg = "#dc2626"
    elif variant == "ghost":
        bg = "transparent"
        active_bg = theme.CARD_HOVER
    else:  # secondary
        bg = theme.CARD
        active_bg = theme.CARD_HOVER

    b = tk.Button(
        parent, text=text, command=command, bg=bg, fg=fg,
        activebackground=active_bg, activeforeground=fg,
        relief="flat", bd=0, highlightthickness=0, cursor="hand2",
        font=theme.font(10, "bold"), padx=16, pady=10,
    )
    if width:
        b.config(width=width)
    return b


def label(parent, text, size=10, color=None, weight="normal", bg=None, **extra):
    """A piece of styled text. Unset color or bg fall back to the theme
    defaults, so callers can just pass what they care about.

    Any extra keyword (e.g. justify="left") is forwarded straight to the
    underlying Tk label, so callers can add layout options without
    touching the theme here.
    """
    return tk.Label(
        parent, text=text, font=theme.font(size, weight),
        fg=color or theme.TEXT, bg=bg or theme.BG,
        **extra,
    )


def entry(parent, show=None):
    """A themed single-line text box. show='*' masks it (for passwords)."""
    e = tk.Entry(
        parent, bg=theme.CARD, fg=theme.TEXT, insertbackground=theme.TEXT,
        # 1px highlight ring in the accent colour lights up when focused -
        # a friendly "I'm typing here" cue instead of the default sunken border.
        relief="flat", bd=0, highlightthickness=1,
        highlightbackground=theme.CARD_HOVER, highlightcolor=theme.ACCENT,
        font=theme.font(10),
    )
    if show:
        e.config(show=show)
    return e


def card(parent, bg=theme.CARD):
    """A padded card container - a rounded-looking panel other widgets sit on.
    The slightly lighter 1px border is what makes it read as 'a card'
    against the background."""
    return tk.Frame(parent, bg=bg, padx=16, pady=16, highlightthickness=1,
                    highlightbackground=theme.CARD_HOVER)


def dropdown(parent, var, values, size=9):
    """A themed dropdown picker built on Tk's OptionMenu.

    `var` is a tk.StringVar that holds whatever the user picks, so the rest
    of the code just calls var.get(). `values` is the list of options.

    Tk quirk: OptionMenu will not accept color / flat-border / font settings
    in its constructor, so we create it plain and apply the theme straight
    after with .config() instead.
    """
    menu = tk.OptionMenu(parent, var, *values)
    # Style the picker button itself...
    menu.config(bg=theme.CARD, fg=theme.TEXT, relief="flat",
                activebackground=theme.CARD_HOVER, activeforeground=theme.TEXT,
                font=theme.font(size))
    # ...and the little dropdown list that appears when it is clicked.
    menu["menu"].config(bg=theme.CARD, fg=theme.TEXT)
    return menu


class Spinner(tk.Label):
    """Animated 'Thinking ...' loading indicator.
    Call start() to show + spin, stop() to hide. Not shown until start()."""

    def __init__(self, parent, text="Thinking", bg=None):
        # The default text just says "Thinking" - the dots are animated in _tick().
        super().__init__(parent, text="", bg=bg or theme.BG,
                          fg=theme.ACCENT, font=theme.font(9))
        self._frame = 0
        self._job = None

    def start(self):
        # Show the label and kick off the animation loop.
        self.config(text="Thinking .")
        self._frame = 1
        self._tick()

    def _tick(self):
        # Cycles through 0-3 dots every 250ms (4 steps * 250ms = one full loop
        # per second), then asks Tk to run _tick again in 250ms.
        self._frame = (self._frame + 1) % 4
        self.config(text="Thinking" + " ." * self._frame)
        # after() schedules a follow-up without blocking the app's window loop.
        self._job = self.after(250, self._tick)

    def stop(self):
        if self._job:
            self.after_cancel(self._job)
            self._job = None
        self.config(text="")
