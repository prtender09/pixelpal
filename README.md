# PIXELPAL - how to run and use this project

A gaming bot to help ease tension with an AI-powered companion.

Welcome! This folder contains the whole PixelPal app: a free, local AI
gaming & entertainment companion. Everything runs on this PC - no
subscriptions, no cloud, no paid APIs.

## What you need (one-time setup, all free)
1. Python 3 - check with:  python --version
2. Ollama - a free program that runs AI models on this PC.
   Install it once, then it sits in your system tray (bottom-right corner).
   - Install with:  winget install --id Ollama.Ollama
   - Download the small brain (model) once:  ollama pull llama3.2:1b
3. This project's virtual environment - already created in .venv-1

## How to run the app (every time)
Open a terminal inside this folder (in VS Code: Terminal > New Terminal),
then type:

    .\.venv-1\Scripts\Activate.ps1
    python main.py

The PixelPal window opens on the Login screen. Create your account on the
"Create an account" card - it's saved only on this PC.

## How to check the app's features
    python -m pytest tests -q
You should see:  37 passed

Open the project page using **Settings > About > Open PixelPal on GitHub**.

## Review changes before syncing to GitHub
In VS Code, run the task **Watch GitHub changes (confirm before push)**.
After a non-ignored file has been unchanged for a few seconds, the task lists
the pending changes and asks before committing and pushing them. Only answer
`y` after reviewing the list; press Enter or type `n` to keep changes local.
The repository is public, so approved files will be visible on GitHub.
Ignored files such as `pixelpal.db` and `.venv-1/` are excluded. Stop the
watcher with Ctrl+C in its task terminal.

## What the folders mean
- main.py      - the app's entry point (run this one)
- src/         - all the app's code, in plain English (every file explains itself)
- tests/       - automated checks that prove the app works (37 of them)
- data/        - optional extra lists (games, quiz, entertainment) you can edit
- pixelpal.db  - the app's memory (created automatically on first run)

## Making a .exe (optional - see Phase 11 notes below)
    .\.venv-1\Scripts\pyinstaller.exe --onefile --windowed --name PixelPal main.py
The finished file appears in dist\Pixelpal.exe.

## Troubleshooting
- "Ollama isn't running" inside the chat? Start Ollama from its tray icon
  (bottom-right corner of the screen). The offline commands (/help, /games,
  /quiz, /joke, /entertainment) still work without it.
- The app's window is blank or a color looks wrong? Restart the app;
  the first run builds pixelpal.db automatically.
- Everything the app remembers (accounts, chats, favourites) lives in
  pixelpal.db in this folder - that's where "user data" persists between
  app runs.
