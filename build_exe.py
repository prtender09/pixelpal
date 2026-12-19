"""Build PixelPal into a single Windows .exe file (Phase 11).

Run it with the project's Python:
    .\\.venv-1\\Scripts\\python.exe build_exe.py
Then the finished app is at  dist\\Pixelpal.exe

What it does (in plain words):
  - It tells PyInstaller to bundle the whole app plus the tkinter and
    requests libraries into one file.
  - The "data" folder (extra game/quiz lists) is copied next to the .exe
    so the finished app finds it.
  - Your saved user data (pixelpal.db) is NOT bundled - on each machine
    the .exe creates its own pixelpal.db right next to itself, so
    accounts and chats stay on that machine.
"""
import subprocess
import sys
import shutil
import os

def main():
    # Use the Python that has pyinstaller installed (the .venv-1 one).
    print("Building PixelPal.exe... this can take a couple of minutes.")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",          # one single .exe, not a folder of files
        "--windowed",         # no black terminal window behind the app
        "--name", "PixelPal",
        main_file := "main.py",
    ]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("\nBuild FAILED - look at the red lines above for what went wrong.")
        return

    # Copy the data folder next to the finished .exe so it can be found.
    exe_dir = os.path.join("dist")
    if os.path.isdir("data") and not os.path.isdir(os.path.join(exe_dir, "data")):
        shutil.copytree("data", os.path.join(exe_dir, "data"))
    print("\nDone! Your app is at  dist\\Pixelpal.exe")
    print("On any computer: it will start Ollama-free - Ollama must be installed")
    print("separately on that machine (one-time, free). The AI chat needs Ollama;")
    print("every other feature (games, quiz, jokes) works without it.")

if __name__ == "__main__":
    main()
