import argparse
import hashlib
import os
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLL_SECONDS = 1
QUIET_SECONDS = 10
COAUTHOR = "Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"


class GitError(RuntimeError):
    pass


def git(*args, check=True):
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check and result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise GitError(f"git {' '.join(args)} failed: {message}")
    return result


def pending_changes():
    return git("status", "--short", "--untracked-files=all").stdout.decode(
        "utf-8", errors="replace"
    ).strip()


def snapshot():
    tracked_changes = git(
        "diff", "--name-only", "--no-renames", "-z", "HEAD", "--"
    ).stdout.split(b"\0")
    untracked = git("ls-files", "--others", "--exclude-standard", "-z").stdout.split(
        b"\0"
    )
    paths = sorted({path for path in tracked_changes + untracked if path})

    digest = hashlib.sha256()
    for relative_path in paths:
        digest.update(relative_path)
        digest.update(b"\0")
        file_path = ROOT / os.fsdecode(relative_path)
        try:
            contents = file_path.read_bytes()
        except FileNotFoundError:
            contents = b"<deleted>"
        digest.update(len(contents).to_bytes(8, "big"))
        digest.update(contents)
    return digest.digest()


def push_changes():
    git("add", "-A")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        print("No staged changes to commit.")
        return

    git("commit", "-m", "Sync workspace changes", "-m", COAUTHOR)
    branch = git("branch", "--show-current").stdout.decode().strip()
    if not branch:
        raise GitError("Cannot push while HEAD is detached.")
    git("push", "origin", branch)
    print(f"Pushed changes to origin/{branch}.")


def watch():
    print(f"Watching {ROOT}")
    print(
        "Automatically pushing non-ignored changes after 10 seconds of inactivity. "
        "Press Ctrl+C in this terminal to stop."
    )

    current_snapshot = snapshot()
    last_change = time.monotonic() if pending_changes() else None

    while True:
        time.sleep(POLL_SECONDS)
        updated_snapshot = snapshot()
        now = time.monotonic()

        if updated_snapshot != current_snapshot:
            current_snapshot = updated_snapshot
            last_change = now

        changes = pending_changes()
        if not changes:
            last_change = None
            continue

        if last_change is None or now - last_change < QUIET_SECONDS:
            continue

        print("\nDetected changes; pushing to GitHub:")
        print(changes)
        push_changes()
        current_snapshot = snapshot()
        last_change = None


def main():
    parser = argparse.ArgumentParser(description="Review and push workspace changes.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="show current non-ignored changes and exit",
    )
    args = parser.parse_args()

    try:
        if args.check:
            print(pending_changes() or "Working tree is clean.")
        else:
            watch()
    except KeyboardInterrupt:
        print("\nGitHub sync watcher stopped.")
    except GitError as error:
        print(f"GitHub sync watcher stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
