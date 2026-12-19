"""PixelPal - application shell: auth flow, sidebar navigation, screen manager.

This is the "frame" of the whole app. It decides what the user sees:
the login/register card when signed out, and the sidebar + screens when
signed in. Each screen in src/ui/screens/ plugs into it here.
"""
import tkinter as tk
from src import config
from src.ui import theme, widgets
from src.ui.screens import (
    dashboard, chat, gaming, entertainment, quiz,
    history, profile, settings, login, register,
)

# The sidebar menu. Each entry is (internal name, the friendly label shown).
# The internal name is used as a key everywhere else, so keep it plain.
NAV = [
    ("dashboard", "🏠  Your dashboard"),
    ("chat", "💬  Chat"),
    ("games", "🎮  Games"),
    ("entertainment", "🍿  Entertainment"),
    ("quiz", "🧠  Quiz"),
    ("history", "🗂  Chat history"),
    ("profile", "👤  Your profile"),
    ("settings", "⚙  Settings"),
]
# Which class to build for each screen name. Screens are only created
# the first time the user opens them, then kept around to reuse.
SCREENS = {
    "dashboard": dashboard.DashboardScreen,
    "chat": chat.ChatScreen,
    "games": gaming.GamingScreen,
    "entertainment": entertainment.EntertainmentScreen,
    "quiz": quiz.QuizScreen,
    "history": history.HistoryScreen,
    "profile": profile.ProfileScreen,
    "settings": settings.SettingsScreen,
}


class App:
    """The whole app in one place: who's signed in, which screen is open,
    and how screens are shown and hidden."""

    def __init__(self, root):
        """Build the first thing the user sees: the login card.

        root is the Tk window that main.py created.
        """
        self.root = root
        self.user = None  # the signed-in user's dict; None while logged out
        self._screens = {}        # name -> screen object, filled in on first use
        self._containers = {}     # name -> the frame the screen is drawn in
        self._nav_buttons = {}    # name -> its sidebar button (to highlight the active one)
        self._active = None       # which screen is showing right now
        self._shell = None        # the sidebar+content frame once logged in
        self._auth_frame = None   # the login/register frame
        self._auth_mode = "login" # which auth card to show: "login" or "register"
        self._build_auth()

    # ---------- helpers the screens rely on ----------
    def after(self, func, *a):
        """Run func on the Tk main thread (safe from worker threads).

        Tk only lets the main thread touch widgets. The chat screen does AI
        work in a background thread, so it hands work back here to run
        safely on the main thread.
        """
        self.root.after(0, lambda: func(*a))

    def get_screen(self, name):
        """Get (and build on first use) the screen called `name`.

        Building a screen once and reusing it means switching between
        screens is instant instead of rebuilding everything each time.
        """
        if name not in self._screens:
            cls = SCREENS[name]
            container = tk.Frame(self.content, bg=theme.BG)
            screen = cls()
            # build() returns the outer frame with the canvas+scrollbar.
            # Pack it into the container so it fills the available space.
            outer = screen.build(container, self)
            outer.pack(fill="both", expand=True)
            self._screens[name] = screen
            self._containers[name] = container
        return self._screens[name]

    # ---------- auth ----------
    def _build_auth(self):
        """Create the login card frame shown before anyone is signed in."""
        self._auth_frame = tk.Frame(self.root, bg=theme.BG)
        self._auth_frame.pack(fill="both", expand=True)
        # Show the login card first.
        self.show_auth("login")

    def show_auth(self, mode):
        """Swap the auth card between 'login' and 'register' views.

        The old card is thrown away and a fresh one is built so the
        text boxes start clean.
        """
        self._auth_mode = mode
        for w in self._auth_frame.winfo_children():
            w.destroy()
        if mode == "register":
            register.RegisterScreen().build(self._auth_frame, self)
        else:
            login.LoginScreen().build(self._auth_frame, self)

    def enter(self, user):
        """Called after a successful login/register: start the main app."""
        self.user = user
        # Throw away the login card and build the sidebar + content area.
        self._auth_frame.destroy()
        self._build_shell()
        self.navigate("dashboard")  # land on the dashboard first

    def logout(self):
        """Sign the user out: forget the session and go back to the login card.

        Everything in memory (open screens, who's signed in) is cleared,
        but nothing in the database is deleted - it's all still there when
        they log back in.
        """
        if self._shell:
            self._shell.destroy()
            self._shell = None
        self._screens.clear()
        self._containers.clear()
        self.user = None
        self._build_auth()

    # ---------- main shell ----------
    def _build_shell(self):
        """Build the signed-in layout: a fixed sidebar on the left and a
        content area on the right where screens appear one at a time."""
        self._shell = tk.Frame(self.root, bg=theme.BG)
        self._shell.pack(fill="both", expand=True)

        # sidebar
        side = tk.Frame(self._shell, bg=theme.PANEL, width=200)
        side.pack(side="left", fill="y")
        # stop the sidebar from shrinking to fit its content - keep it 200px wide
        side.pack_propagate(False)
        widgets.label(side, "🎯 PIXELPAL", size=16, weight="bold",
                      color=theme.ACCENT, bg=theme.PANEL).pack(anchor="w", padx=14, pady=(16, 4))
        widgets.label(side, "local AI companion", size=8, color=theme.MUTED,
                      bg=theme.PANEL).pack(anchor="w", padx=14)

        # one button per menu entry. n=name captures the current loop value
        # so each button opens its own screen (a classic lambda gotcha).
        for name, label in NAV:
            b = tk.Button(side, text=label, anchor="w", bd=0, relief="flat",
                          bg=theme.PANEL, fg=theme.TEXT, activebackground=theme.CARD_HOVER,
                          activeforeground=theme.TEXT, font=theme.font(11),
                          padx=14, pady=9, cursor="hand2",
                          command=lambda n=name: self.navigate(n))
            b.pack(fill="x", pady=1)
            self._nav_buttons[name] = b

        side.pack(fill="y")  # keep it simple: top-aligned
        widgets.label(side, f"signed in as {self.user['username']}", size=8,
                      color=theme.MUTED, bg=theme.PANEL).pack(anchor="w", padx=14, pady=(12, 0))
        widgets.button(side, "Log out", self.logout).pack(anchor="w", padx=14, pady=(4, 14))

        # content
        # This is the empty box that screens fill in when they're opened.
        self.content = tk.Frame(self._shell, bg=theme.BG)
        self.content.pack(side="left", fill="both", expand=True)

    def navigate(self, name):
        """Show the screen called `name` and hide every other one.

        Screens stay built (in memory) - only their visibility changes -
        so switching between them is instant.
        """
        for c in self._containers.values():
            c.pack_forget()  # forget() un-displays without deleting the widgets
        self.get_screen(name)
        self._containers[name].pack(fill="both", expand=True)
        self._mark_active(name)

    def _mark_active(self, name):
        """Highlight the sidebar button of the screen that's open.

        The open one gets the purple fill; the rest go back to the panel
        colour - a clear "you are here" cue.
        """
        for n, b in self._nav_buttons.items():
            if n == name:
                b.config(bg=theme.ACCENT, fg="white")
            else:
                b.config(bg=theme.PANEL, fg=theme.TEXT)
        self._active = name
