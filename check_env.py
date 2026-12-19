import sys
import sqlite3

try:
    import tkinter
except ImportError:
    tkinter = None

print("Python :", sys.version.split()[0])
print("Tkinter: " + ("OK" if tkinter is not None else "MISSING"))
print("SQLite :", sqlite3.sqlite_version, " OK")
print("ENV OK")
