"""PixelPal - local SQLite database layer.

This is the only file that talks to pixelpal.db. Everything (users, chats,
games, entertainment picks, quiz data) is stored on this computer -
no cloud, no servers. The rest of the app imports from here.
"""
import sqlite3, os, hashlib, secrets, json

# Project root (two levels up from this file: src/database.py -> src -> project folder)
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where the database file lives: <project>/pixelpal.db
DB_PATH = os.path.join(BASE, "pixelpal.db")
# Where optional data JSON files (games.json etc.) live: <project>/data
DATA_DIR = os.path.join(BASE, "data")


def get_connection():
    """Open the database and return a connection ready to use.

    Two important things are set up here:
    - row_factory = sqlite3.Row makes each query result behave like a dict,
      so we can write row["username"] instead of row[1].
    - PRAGMA foreign_keys = ON switches on SQLite's "foreign key" rules:
      when a row gets deleted, related rows can be cleaned up automatically.
      Without this line, those rules would be silently ignored.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Create the database tables if they don't exist yet.

    "IF NOT EXISTS" means it's safe to run on every app start - on the
    first run the tables are made, after that nothing happens.
    Each table is explained in a comment just above its CREATE statement.
    """
    conn = get_connection(); c = conn.cursor()
    # users: one row per account. created_at is filled in by SQLite
    # with the time of registration, if not provided.
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, salt TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (datetime('now')))""")
    # user_preferences: per-user settings (key/value pairs, e.g. chosen AI model).
    # ON DELETE CASCADE means: if the user is deleted, their preferences vanish too.
    c.execute("""CREATE TABLE IF NOT EXISTS user_preferences (
        user_id INTEGER NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
        PRIMARY KEY (user_id, key),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
    # conversations: one row per chat thread a user has in the Chat screen.
    c.execute("""CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        title TEXT NOT NULL DEFAULT 'New Chat',
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        updated_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
    # messages: the individual lines inside a chat. role is always one of
    # 'user' (typed by the person) or 'assistant' (PixelPal's reply).
    c.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('user','assistant','system')),
        content TEXT NOT NULL, timestamp TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE)""")
    # games: the game catalogue. mode = singleplayer/multiplayer,
    # style = casual/competitive/story.
    c.execute("""CREATE TABLE IF NOT EXISTS games (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, genre TEXT NOT NULL,
        platform TEXT NOT NULL DEFAULT 'PC', mode TEXT NOT NULL DEFAULT 'singleplayer',
        style TEXT NOT NULL DEFAULT 'casual', description TEXT NOT NULL DEFAULT '')""")
    # favourite_games: which games each user starred. A (user_id, game_id) pair
    # is the row's identity - one star per user per game.
    c.execute("""CREATE TABLE IF NOT EXISTS favourite_games (
        user_id INTEGER NOT NULL, game_id INTEGER NOT NULL,
        added_at TEXT NOT NULL DEFAULT (datetime('now')),
        PRIMARY KEY (user_id, game_id),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE)""")
    # entertainment: movie/TV/music suggestions, grouped by category.
    c.execute("""CREATE TABLE IF NOT EXISTS entertainment (
        id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL,
        title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '')""")
    # quiz_questions: multiple-choice questions with one correct and three wrong answers.
    c.execute("""CREATE TABLE IF NOT EXISTS quiz_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL DEFAULT 'gaming',
        difficulty TEXT NOT NULL DEFAULT 'easy' CHECK (difficulty IN ('easy','medium','hard')),
        question TEXT NOT NULL, correct_answer TEXT NOT NULL,
        wrong1 TEXT NOT NULL, wrong2 TEXT NOT NULL, wrong3 TEXT NOT NULL)""")
    # quiz_scores: every completed quiz round is recorded here, newest last.
    c.execute("""CREATE TABLE IF NOT EXISTS quiz_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        category TEXT NOT NULL DEFAULT 'gaming', difficulty TEXT NOT NULL DEFAULT 'easy',
        score INTEGER NOT NULL, total INTEGER NOT NULL,
        played_at TEXT NOT NULL DEFAULT (datetime('now')),
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE)""")
    # commit saves the table creation; close releases the file lock.
    conn.commit(); conn.close()


# ---- password hashing (PBKDF2-HMAC-SHA256, 100k iters) ----
# We never store the real password. Instead we store a scrambled version
# ("hash") that cannot be turned back into the password. To check a login
# we re-scramble the typed password the same way and compare the two.

def generate_salt():
    """Make a random "salt" - a random jumble of characters mixed into the
    password before scrambling. Each account gets its own, so two users
    with the same password end up with two different stored hashes."""
    return secrets.token_hex(16)

def hash_password(password, salt_hex):
    """Scramble the password with the salt, 100,000 rounds.

    The 100,000 rounds on purpose make this slow (about a tenth of a
    second), so anyone trying to guess a password offline by thousands of
    attempts takes hours. Returns the scrambled result as readable text.
    """
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000).hex()

def verify_password(password, salt_hex, stored_hash):
    """Check a typed password against the stored scrambled version.

    Scrambles the typed password with the same salt and compares it with
    what's in the database. Returns True only if they match exactly."""
    return hash_password(password, salt_hex) == stored_hash


# ---- users ----
def register_user(username, email, password):
    """Create a new account after checking the inputs make sense.

    Returns {"ok": True, "user_id": ...} on success, or
    {"ok": False, "error": "..."} explaining what went wrong.
    """
    # trim spaces around the username; lowercase the email so
    # "Bob@x.com" and "bob@x.com" are treated as the same address.
    username = username.strip(); email = email.strip().lower()
    if len(username) < 3:
        return {"ok": False, "error": "Username must be at least 3 characters."}
    # basic shape check: an email has an @ and a dot in the domain part.
    if "@" not in email or "." not in email:
        return {"ok": False, "error": "Enter a valid email address."}
    if len(password) < 6:
        return {"ok": False, "error": "Password must be at least 6 characters."}
    # generate this account's own salt, then scramble the password with it.
    salt = generate_salt(); ph = hash_password(password, salt)
    conn = get_connection(); c = conn.cursor()
    try:
        # ? are placeholders - SQLite fills them in safely, which keeps
        # special characters (like quotes) from breaking the query.
        c.execute("INSERT INTO users (username,email,password_hash,salt) VALUES (?,?,?,?)",
                  (username, email, ph, salt))
        conn.commit()
        # lastrowid is the number SQLite gave to the row we just added.
        return {"ok": True, "user_id": c.lastrowid}
    except sqlite3.IntegrityError:
        # "IntegrityError" means the UNIQUE rule stopped us:
        # this username or email is already taken.
        return {"ok": False, "error": "Username or email already exists."}
    finally:
        conn.close()

def authenticate_user(username, password):
    """Check login. The identifier may be the username OR the email.

    Returns {"ok": True, "user": {...}} on success, otherwise
    {"ok": False, "error": "..."}.
    """
    u = username.strip()
    conn = get_connection(); c = conn.cursor()
    # Look for a row where the username matches exactly, or the email matches
    # in lower case (emails are stored lower-cased at registration).
    c.execute("SELECT id,username,email,password_hash,salt FROM users WHERE username=? OR email=?",
              (u, u.lower()))
    row = c.fetchone(); conn.close()
    if row is None:
        return {"ok": False, "error": "No account found with that username or email."}
    if not verify_password(password, row["salt"], row["password_hash"]):
        return {"ok": False, "error": "Incorrect password."}
    # row["id"] is the database's own number for this user - the app
    # remembers it so it knows whose data belongs to whom.
    return {"ok": True, "user": {"id": row["id"], "username": row["username"], "email": row["email"]}}

def get_user_by_id(uid):
    """Fetch one account by its number.

    Returns the row as a plain dict (id, username, email, created_at),
    or None if no such user exists.
    """
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT id,username,email,created_at FROM users WHERE id=?", (uid,))
    row = c.fetchone(); conn.close()
    return dict(row) if row else None

def delete_user(uid):
    """Delete an account.

    Because of the ON DELETE CASCADE rules set up in init_db(), the user's
    chats, messages, favourites and quiz scores are all deleted too.
    """
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE id=?", (uid,))
    conn.commit(); conn.close()


# ---- preferences ----
def set_preference(uid, key, value):
    """Save (or update) one setting for one user.

    "ON CONFLICT ... DO UPDATE" means: if this user already has a value
    for that key, replace it; otherwise insert a new row. So calling this
    twice just gives the latest value - no duplicate rows.
    """
    conn = get_connection()
    conn.execute("INSERT INTO user_preferences (user_id,key,value) VALUES (?,?,?) "
                 "ON CONFLICT(user_id,key) DO UPDATE SET value=excluded.value", (uid, key, value))
    conn.commit(); conn.close()

def get_preference(uid, key):
    """Get one setting's value for a user, or None if it was never set."""
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT value FROM user_preferences WHERE user_id=? AND key=?", (uid, key))
    row = c.fetchone(); conn.close()
    return row["value"] if row else None

def get_all_preferences(uid):
    """Get all of a user's settings at once, as a dict like {"model": "..."}."""
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT key,value FROM user_preferences WHERE user_id=?", (uid,))
    rows = c.fetchall(); conn.close()
    return {r["key"]: r["value"] for r in rows}


# ---- conversations & messages ----
def create_conversation(uid, title="New Chat"):
    """Start a new chat thread for a user; returns the thread's number (id)."""
    conn = get_connection(); c = conn.cursor()
    c.execute("INSERT INTO conversations (user_id,title) VALUES (?,?)", (uid, title))
    conn.commit(); cid = c.lastrowid; conn.close()
    return cid

def list_conversations(uid):
    """All chat threads for a user, newest first.

    Each item is a dict with id, title, created_at and updated_at.
    """
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT id,title,created_at,updated_at FROM conversations WHERE user_id=? "
              "ORDER BY updated_at DESC", (uid,))
    rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]

def add_message(conv_id, role, content):
    """Add one line to a chat thread and mark the thread as 'updated now'.

    role is 'user' or 'assistant'. Updating updated_at is what makes the
    newest chat appear at the top of the conversation list.
    """
    conn = get_connection()
    conn.execute("INSERT INTO messages (conversation_id,role,content) VALUES (?,?,?)",
                 (conv_id, role, content))
    conn.execute("UPDATE conversations SET updated_at=datetime('now') WHERE id=?", (conv_id,))
    conn.commit(); conn.close()

def get_messages(conv_id):
    """All the lines in one chat, oldest first (so they read in order)."""
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT role,content,timestamp FROM messages WHERE conversation_id=? ORDER BY id ASC",
              (conv_id,))
    rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]

def delete_conversation(conv_id):
    """Delete a chat thread and all of its lines (cascades automatically)."""
    conn = get_connection()
    conn.execute("DELETE FROM conversations WHERE id=?", (conv_id,))
    conn.commit(); conn.close()

def rename_conversation(conv_id, title):
    """Change a chat thread's title (e.g. to its first message)."""
    conn = get_connection()
    conn.execute("UPDATE conversations SET title=? WHERE id=?", (title, conv_id))
    conn.commit(); conn.close()


# ---- games ----
# Starter catalogue used the very first time the app runs.
# Later, users can add their own games from the Games screen.
_DEFAULT_GAMES = [
    {"name": "Stardew Valley", "genre": "Simulation", "platform": "PC", "mode": "singleplayer", "style": "casual", "description": "Relaxing farm life, community, and exploration."},
    {"name": "Hollow Knight", "genre": "Metroidvania", "platform": "PC", "mode": "singleplayer", "style": "story", "description": "Beautiful 2D action exploration in an underground insect world."},
    {"name": "Minecraft", "genre": "Sandbox", "platform": "PC", "mode": "singleplayer", "style": "casual", "description": "Build, explore, and survive in a blocky open world."},
    {"name": "League of Legends", "genre": "MOBA", "platform": "PC", "mode": "multiplayer", "style": "competitive", "description": "5v5 team-based online battles with many champions."},
    {"name": "The Witcher 3", "genre": "RPG", "platform": "PC", "mode": "singleplayer", "style": "story", "description": "Epic story-driven open-world RPG in a fantasy world."},
    {"name": "Celeste", "genre": "Platformer", "platform": "PC", "mode": "singleplayer", "style": "casual", "description": "Challenging yet forgiving precision platformer."},
    {"name": "Terraria", "genre": "Sandbox", "platform": "PC", "mode": "singleplayer", "style": "casual", "description": "2D sandbox with crafting, combat, and massive worlds."},
    {"name": "Overwatch 2", "genre": "Shooter", "platform": "PC", "mode": "multiplayer", "style": "competitive", "description": "Team-based hero shooter with many playable characters."},
]

def _load_json(filename, default):
    """Try to read data/<filename> as JSON.

    If the file exists and is readable, its contents are used (this lets
    the user extend the starter lists by hand). Otherwise - file missing,
    or the JSON is broken - the default list is used instead, so the app
    never crashes because of a bad file.
    """
    p = os.path.join(DATA_DIR, filename)
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default
    return default

def seed_games_if_empty():
    """Fill the games table with starter data - but only if it's empty.

    'Seed' means 'plant some first content'. On the very first run the
    table is empty and the starter games are added; afterwards this does
    nothing, so games the user added or removed are never overwritten.
    """
    conn = get_connection(); c = conn.cursor()
    # Count how many games exist right now.
    c.execute("SELECT COUNT(*) AS n FROM games"); n = c.fetchone()["n"]; conn.close()
    if n > 0:
        return  # table already has games - leave it alone
    # Prefer data/games.json if the user supplied one; fall back to the built-in list.
    games = _load_json("games.json", _DEFAULT_GAMES)
    conn = get_connection()
    for g in games:
        # g.get("platform", "PC") means: use the file's value if present,
        # otherwise default to PC - so partial entries still work.
        conn.execute("INSERT INTO games (name,genre,platform,mode,style,description) VALUES (?,?,?,?,?,?)",
                     (g["name"], g["genre"], g.get("platform", "PC"), g.get("mode", "singleplayer"),
                      g.get("style", "casual"), g.get("description", "")))
    conn.commit(); conn.close()

def list_games(genre=None, platform=None, mode=None, style=None):
    """Get games, optionally narrowed by filters.

    Any filter left as None means "don't care" (match everything).
    Returns a list of dicts, one per game, sorted by name.
    """
    # Start from "all games" (WHERE 1=1 is just "always true"), then
    # tack on one extra condition for each filter that was actually given.
    q = "SELECT * FROM games WHERE 1=1"; args = []
    if genre: q += " AND genre=?"; args.append(genre)
    if platform: q += " AND platform=?"; args.append(platform)
    if mode: q += " AND mode=?"; args.append(mode)
    if style: q += " AND style=?"; args.append(style)
    q += " ORDER BY name"
    conn = get_connection(); c = conn.cursor()
    c.execute(q, args); rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]

def add_game(name, genre, platform="PC", mode="singleplayer", style="casual", description=""):
    """Add a game to the catalogue; returns the new game's number (id).

    The optional arguments have sensible defaults so the user only has
    to fill in name and genre in the UI.
    """
    conn = get_connection(); c = conn.cursor()
    c.execute("INSERT INTO games (name,genre,platform,mode,style,description) VALUES (?,?,?,?,?,?)",
              (name, genre, platform, mode, style, description))
    conn.commit(); gid = c.lastrowid; conn.close()
    return gid

def delete_game(gid):
    """Remove a game from the catalogue by its number.

    Any stars pointing at it disappear too (cascaded in the table setup).
    """
    conn = get_connection()
    conn.execute("DELETE FROM games WHERE id=?", (gid,))
    conn.commit(); conn.close()

def toggle_favourite(uid, gid):
    """Star or unstar a game for a user - whichever they didn't have yet.

    Returns True if it is a favourite AFTER the call, False if it was
    just removed. This one function does both directions.
    """
    conn = get_connection(); c = conn.cursor()
    # Check whether the star already exists...
    c.execute("SELECT 1 FROM favourite_games WHERE user_id=? AND game_id=?", (uid, gid))
    if c.fetchone():
        # ...it does: remove it (unstar).
        conn.execute("DELETE FROM favourite_games WHERE user_id=? AND game_id=?", (uid, gid)); fav = False
    else:
        # ...it doesn't: add it (star).
        conn.execute("INSERT INTO favourite_games (user_id,game_id) VALUES (?,?)", (uid, gid)); fav = True
    conn.commit(); conn.close()
    return fav

def list_favourites(uid):
    """All the games a user has starred, as full game dicts sorted by name."""
    conn = get_connection(); c = conn.cursor()
    # JOIN combines the games table with the stars table, keeping only
    # games this user starred.
    c.execute("SELECT g.* FROM games g JOIN favourite_games f ON g.id=f.game_id "
              "WHERE f.user_id=? ORDER BY g.name", (uid,))
    rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]


# ---- entertainment ----
# Starter movie/TV/music suggestions for the very first run.
_DEFAULT_ENTERTAINMENT = [
    {"category": "movie", "title": "The Grand Budapest Hotel", "description": "Colorful Wes Anderson caper with sharp writing."},
    {"category": "movie", "title": "Spider-Man: Into the Spider-Verse", "description": "Animated superhero film famous for its visual style."},
    {"category": "tv", "title": "Frieren: Beyond Journey's End", "description": "Quiet fantasy series about an elf mage after the quest."},
    {"category": "tv", "title": "The Bear", "description": "High-energy drama set in a Chicago restaurant."},
    {"category": "music", "title": "Minecraft soundtrack", "description": "Calm, ambient game music great for relaxing."},
]

def seed_entertainment_if_empty():
    """Fill the entertainment table with starter picks, only when empty.

    Same 'seed' idea as games: first run plants starter data, later runs
    leave whatever is there untouched.
    """
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT COUNT(*) AS n FROM entertainment"); n = c.fetchone()["n"]; conn.close()
    if n > 0:
        return
    items = _load_json("entertainment.json", _DEFAULT_ENTERTAINMENT)
    conn = get_connection()
    for e in items:
        conn.execute("INSERT INTO entertainment (category,title,description) VALUES (?,?,?)",
                     (e["category"], e["title"], e.get("description", "")))
    conn.commit(); conn.close()

def list_entertainment(category=None):
    """Get entertainment picks, optionally only one category
    ('movie', 'tv' or 'music'). None means all. Sorted by title."""
    q = "SELECT * FROM entertainment WHERE 1=1"; args = []
    if category:
        q += " AND category=?"; args.append(category)
    q += " ORDER BY title"
    conn = get_connection(); c = conn.cursor()
    c.execute(q, args); rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]


# ---- quiz ----
# A few starter questions used on the very first run.
_DEFAULT_QUIZ = [
    {"category": "gaming", "difficulty": "easy", "question": "Which game features a farm where you grow crops and befriend villagers?",
     "correct_answer": "Stardew Valley", "wrong1": "Hollow Knight", "wrong2": "Minecraft", "wrong3": "Overwatch 2"},
    {"category": "gaming", "difficulty": "easy", "question": "What genre is The Witcher 3?",
     "correct_answer": "RPG", "wrong1": "MOBA", "wrong2": "Shooter", "wrong3": "Racing"},
    {"category": "movies", "difficulty": "medium", "question": "Who directed The Grand Budapest Hotel?",
     "correct_answer": "Wes Anderson", "wrong1": "Christopher Nolan", "wrong2": "Quentin Tarantino", "wrong3": "Martin Scorsese"},
]

def seed_quiz_if_empty():
    """Fill the quiz table with starter questions, only when empty."""
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT COUNT(*) AS n FROM quiz_questions"); n = c.fetchone()["n"]; conn.close()
    if n > 0:
        return
    questions = _load_json("quiz.json", _DEFAULT_QUIZ)
    conn = get_connection()
    for q in questions:
        conn.execute("INSERT INTO quiz_questions (category,difficulty,question,correct_answer,wrong1,wrong2,wrong3) "
                     "VALUES (?,?,?,?,?,?,?)",
                     # .get with a default keeps partial entries in quiz.json working.
                     (q.get("category", "gaming"), q.get("difficulty", "easy"), q["question"],
                      q["correct_answer"], q["wrong1"], q["wrong2"], q["wrong3"]))
    conn.commit(); conn.close()

def get_quiz_questions(category=None, difficulty=None, limit=10):
    """Pull up to `limit` quiz questions, optionally narrowed by
    category and difficulty (easy/medium/hard). Returns a list of dicts."""
    q = "SELECT * FROM quiz_questions WHERE 1=1"; args = []
    if category:
        q += " AND category=?"; args.append(category)
    if difficulty:
        q += " AND difficulty=?"; args.append(difficulty)
    q += " LIMIT ?"
    args.append(limit)
    conn = get_connection(); c = conn.cursor()
    c.execute(q, args); rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]

def record_quiz_score(uid, category, difficulty, score, total):
    """Save the result of one quiz round so it shows up in the history
    and the Profile screen. score is how many right, total how many there were."""
    conn = get_connection()
    conn.execute("INSERT INTO quiz_scores (user_id,category,difficulty,score,total) VALUES (?,?,?,?,?)",
                 (uid, category, difficulty, score, total))
    conn.commit(); conn.close()

def get_quiz_scores(uid):
    """All of a user's past quiz rounds, most recent first.

    Each item has category, difficulty, score, total and played_at.
    """
    conn = get_connection(); c = conn.cursor()
    c.execute("SELECT category,difficulty,score,total,played_at FROM quiz_scores "
              "WHERE user_id=? ORDER BY played_at DESC", (uid,))
    rows = c.fetchall(); conn.close()
    return [dict(r) for r in rows]
