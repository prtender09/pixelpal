# PixelPal - Local AI Gaming & Entertainment Companion

A free, offline-first desktop application for gaming recommendations, entertainment suggestions, quizzes, and AI chat — all running locally on your PC with zero subscriptions.

## What You Need (One-Time Setup)

1. **Python 3** — check with `python --version`
2. **Ollama** — runs AI models locally on your PC
   - Install: `winget install --id Ollama.Ollama`
   - Download model: `ollama pull llama3.2:1b`
3. **Virtual environment** — already created at `.venv-1`

## How to Run

Open a terminal in the project folder and run:

```powershell
.\.venv-1\Scripts\Activate.ps1
python main.py
```

The app opens on the **Login** screen. Create an account (stored locally in SQLite).

## Features

- **AI Chat** — Talk to a local AI (llama3.2:1b via Ollama)
- **Offline Commands** — Work without Ollama: `/help`, `/games`, `/joke`, `/quiz`, `/entertainment`
- **Game Catalogue** — 8 starter games with filters (genre, mode, style), favourites, add/remove
- **Entertainment** — Movies, TV shows, music picks with category filters + jokes
- **Quiz** — Multiple-choice questions, 3 difficulties, score tracking, history
- **Chat History** — Saved conversations, open/delete, persists across restarts
- **Profile & Settings** — User info, preferences, model selection, account deletion

## Running Tests

```powershell
python -m pytest tests -q
```

Expected: **44 tests passed** (37 data-layer + 7 UI smoke tests)

## Building the Executable

```powershell
.\.venv-1\Scripts\python.exe build_exe.exe
```

Output: `dist/PixelPal.exe` (~15 MB). Ollama must be installed separately on the target machine.

## Project Structure

```
pixelpal/
├── main.py              # Entry point
├── build_exe.py         # PyInstaller build script
├── check_env.py         # Environment checker
├── requirements.txt     # Dependencies
├── README.md            # This file
├── TESTING.md           # Manual testing checklist
├── .gitignore           # Excludes db, venv, caches
├── data/                # Editable JSON seeds (games, entertainment, quiz)
├── pixelpal.db          # SQLite database (auto-created)
├── src/
│   ├── config.py        # Paths, constants, Ollama URL
│   ├── database.py      # All SQLite operations
│   ├── auth.py          # Registration, login, preferences
│   ├── ollama_handler.py # Local Ollama HTTP bridge
│   ├── bot/
│   │   ├── chatbot.py   # Chat routing + AI integration
│   │   └── commands.py  # Offline /commands
│   ├── features/
│   │   ├── games.py     # Game catalogue & recommendations
│   │   ├── entertainment.py # Movies, TV, music, jokes
│   │   └── quiz.py      # Quiz logic & scoring
│   └── ui/
│       ├── theme.py     # Dark theme colors & fonts
│       ├── widgets.py   # Reusable UI components
│       ├── main_window.py # App shell, sidebar, navigation
│       └── screens/     # 10 screen classes
│           ├── login.py
│           ├── register.py
│           ├── dashboard.py
│           ├── chat.py
│           ├── gaming.py
│           ├── entertainment.py
│           ├── quiz.py
│           ├── history.py
│           ├── profile.py
│           └── settings.py
└── tests/               # 44 automated tests
```

## Troubleshooting

| Issue | Fix |
|---|---|
| "Ollama isn't running" | Start Ollama from tray icon (bottom-right) |
| AI chat not responding | Run `ollama pull llama3.2:1b` and ensure Ollama is running |
| Colors hard to see | Theme updated — text is now pure white on dark bubbles |
| Tests fail | Run `python -m pytest tests -q` — 44 should pass |
| App won't start | Check `python check_env.py` — should print ENV OK |

All data stays local in `pixelpal.db`. No cloud, no accounts, no paid APIs.