"""PixelPal - shared UI theme: dark gaming palette with purple/blue accents.

All the app's colors live here in one place. Pick a different value
below and the whole app's look updates at once - no need to hunt
through every screen.
"""

# The "ink" of the app: every color used anywhere in the UI.
BG = "#0a0c14"          # deep midnight - main window background
PANEL = "#111522"       # sidebar / panels - slightly lighter than BG
CARD = "#1a1f36"        # cards, buttons - elevated surface
CARD_HOVER = "#252d4a"  # button hover / pressed state
ACCENT = "#a855f7"      # vibrant purple - primary brand color
ACCENT_GLOW = "#d946ef" # bright magenta - glow/hover accent
ACCENT_2 = "#06b6d4"    # cyan accent - secondary brand color (chat user messages)
ACCENT_3 = "#f59e0b"    # amber accent - warnings, highlights
SUCCESS = "#22c55e"     # green - success states
OK = "#22c55e"          # alias for SUCCESS - used in legacy code
TEXT = "#f8fafc"        # pure white - primary text
MUTED = "#94a3b8"       # slate gray - secondary text (alias for TEXT_DIM)
TEXT_DIM = "#94a3b8"    # slate gray - secondary text
DANGER = "#ef4444"      # red - errors / destructive
FONT = "Segoe UI"       # the font family used throughout the app


def font(size=10, weight="normal"):
    """Tk font tuple, e.g. font(14, 'bold').

    Tk widgets don't take a font object - they take a little tuple like
    ("Segoe UI", 14, "bold"). This helper builds that tuple in one spot
    so the style stays consistent.
    """
    return (FONT, size, weight)
