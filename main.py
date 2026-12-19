"""PixelPal - the app's entry point.

Sets everything up when the app starts: creates the local database file,
adds the starter content (games, entertainment, quiz questions), then
opens the main window and runs it until the user closes it.

Run the app with:  python main.py
"""
import tkinter as tk
from src import config, database
from src.ui import theme
from src.ui.main_window import App


def main():
    """Start PixelPal: get the database ready, then open and run the window."""
    # Create pixelpal.db and all its tables if they are missing.
    # Safe to run every time the app starts - it never creates duplicates.
    database.init_db()
    # Fill in the starter content, but only if the tables are still empty
    # (so anything the user added by hand is kept).
    database.seed_games_if_empty()
    database.seed_entertainment_if_empty()
    database.seed_quiz_if_empty()

    root = tk.Tk()  # the main top-level window
    root.title(f"{config.APP_NAME} - local AI companion")
    root.geometry("1000x640")  # the window's starting size, in pixels
    root.minsize(860, 560)    # the smallest size the window may be shrunk to
    root.configure(bg=theme.BG)
    App(root)  # build the whole UI (login screen first) inside the window
    root.mainloop()  # keep the window open and respond to clicks/typing until it's closed


if __name__ == "__main__":
    main()
