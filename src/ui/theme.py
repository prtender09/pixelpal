"""PixelPal - shared UI theme: dark gaming palette with purple/blue accents.

All the app's colors live here in one place. Pick a different value
below and the whole app's look updates at once - no need to hunt
through every screen.
"""

# The "ink" of the app: every color used anywhere in the UI.
BG = "#0d0f17"          # main window background (the darkest layer, behind everything)
PANEL = "#141828"       # sidebar / panels
CARD = "#1d2235"       # cards, buttons
CARD_HOVER = "#282f4a"  # button hover
ACCENT = "#7c5cff"      # purple accent - the app's signature color, used for the main actions
ACCENT_2 = "#4d8dff"    # blue accent - used for "you" in chat, stat tiles, tags
TEXT = "#e8eaf6"        # primary text (the words you read most)
MUTED = "#98a0b8"       # secondary text (hints, labels, "small print")
DANGER = "#ff5c7a"      # errors / destructive
OK = "#3ddc97"          # success
FONT = "Segoe UI"       # the font family used throughout the app


def font(size=10, weight="normal"):
    """Tk font tuple, e.g. font(14, 'bold').

    Tk widgets don't take a font object - they take a little tuple like
    ("Segoe UI", 14, "bold"). This helper builds that tuple in one spot
    so the style stays consistent.
    """
    return (FONT, size, weight)
