"""PixelPal - shared settings: paths, Ollama endpoint, app constants.

Every value the app needs to tweak (where files live, which AI model to
ask for, names, version) is collected in this one file, so no other file
has to hardcode them or remember them in several places.
"""
import os
import sys


def _base_dir():
    """Work out the folder where PixelPal stores its data.

    - Normal run (running with python main.py): the project folder,
      i.e. the parent of the src/ folder this file lives in.
    - Frozen (.exe) run: next to the .exe itself, so user data persists
      no matter where the .exe lives.
    """
    # "frozen" is an attribute PyInstaller adds when the app is a packaged .exe.
    # getattr(..., False) means: use it if it exists, otherwise treat it as False.
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    # __file__ is this file's path; dirname twice goes up to the project root.
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# The main folder all data lives under.
BASE = _base_dir()
# Where the SQLite database file is kept.
DB_PATH = os.path.join(BASE, "pixelpal.db")
# Where optional extra JSON data files (games.json etc.) live.
DATA_DIR = os.path.join(BASE, "data")

# App identity, used in window titles and the About card.
APP_NAME = "PixelPal"
APP_VERSION = "0.1.0"
GITHUB_URL = "https://github.com/prtender09/pixelpal"

# Ollama local AI endpoint (always on this PC, no cloud, no API key).
# Ollama is a free program that runs AI models locally; it listens here.
OLLAMA_URL = "http://localhost:11434"
# How long (in seconds) to wait for the AI to answer before giving up.
OLLAMA_TIMEOUT = 120
# The model name asked for when the user has not picked one in Settings.
DEFAULT_MODEL = "llama3.2:1b"
