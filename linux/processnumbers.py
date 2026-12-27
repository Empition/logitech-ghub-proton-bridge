#!/usr/bin/env python3
"""Lets G HUB forget the process numbers of the games before it starts.

G HUB stores the last process number of each game in its settings. Under Proton the numbers are given out again at every
start, often the same few. An old number can then belong to the signal program of another game, and G HUB shows the profile
of the wrong game. Without a stored number G HUB goes by the path of the program, which is always right.

Usage: processnumbers.py <settings.db> <backup folder>
"""
import glob
import json
import os
import shutil
import sqlite3
import sys


def forget(database, backup):
    """Returns how many numbers were removed. Nothing else in the settings changes."""
    if not os.path.exists(database):
        return 0
    connection = sqlite3.connect(database, timeout=5)
    try:
        rows = connection.execute("SELECT _id, file FROM data").fetchall()
        changed, count = [], 0
        for row, content in rows:
            settings = json.loads(content)
            games = [a for a in settings.get("applications", {}).get("applications", []) if "processId" in a]
            for game in games:
                del game["processId"]
            if games:
                text = json.dumps(settings, indent=2, ensure_ascii=False)
                changed.append((text.encode() if isinstance(content, bytes) else text, row))
                count += len(games)
        if changed:
            os.makedirs(backup, exist_ok=True)
            for old in glob.glob(glob.escape(backup) + "/settings.db*"):
                os.remove(old)
            for part in glob.glob(glob.escape(database) + "*"):
                shutil.copy2(part, backup)
            with connection:                                # all or nothing
                connection.executemany("UPDATE data SET file = ? WHERE _id = ?", changed)
        return count
    finally:
        connection.close()


if __name__ == "__main__":
    try:
        forget(sys.argv[1], sys.argv[2])
    except (OSError, ValueError, AttributeError, TypeError, sqlite3.Error) as problem:      # G HUB starts all the same
        print("Old process numbers were not removed:", problem, file=sys.stderr)
