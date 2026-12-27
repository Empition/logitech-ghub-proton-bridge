#!/usr/bin/env python3
"""Watches which window is in front and switches the matching signal program on (file <signal>.on).

Usage: gamefocus.py <signal folder> <games.txt>
Reads only the program name (WM_CLASS) of the window in front. No titles, no contents, nothing is saved.
"""
import os
import re
import signal
import subprocess
import sys

DESKTOP = "desktop-signal"


def read_games(path):
    """games.txt: one 'Game.exe = Signal' per line -> {'game.exe': 'Signal'}"""
    games = {}
    with open(path) as f:
        for line in f:
            if "=" in line and not line.lstrip().startswith("#"):
                program, signal = line.split("=", 1)
                games[program.strip().lower()] = signal.strip()
    return games


def program_in_front(line):
    window = re.search(r"0x[0-9a-f]+", line)
    if not window or int(window[0], 16) == 0:
        return ""
    answer = subprocess.run(["xprop", "-id", window[0], "WM_CLASS"], capture_output=True, text=True).stdout
    name = re.search(r'"([^"]*)"', answer)
    return name[1].lower() if name else ""


def switch(folder, signals, wanted):
    """All signals off, then the wanted one on."""
    for signal in signals:
        if signal != wanted and os.path.exists(f"{folder}/{signal}.on"):
            os.remove(f"{folder}/{signal}.on")
    open(f"{folder}/{wanted}.on", "w").close()


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))      # so that xprop is closed too, see finally
    folder, games_file = sys.argv[1:3]
    last = None
    watch = subprocess.Popen(["xprop", "-root", "-spy", "_NET_ACTIVE_WINDOW"], stdout=subprocess.PIPE, text=True, bufsize=1)
    try:
        for line in watch.stdout:
            games = read_games(games_file)
            wanted = games.get(program_in_front(line), DESKTOP)
            if wanted != last:
                last = wanted
                switch(folder, set(games.values()) | {DESKTOP}, wanted)
    finally:
        watch.terminate()
        watch.wait()


if __name__ == "__main__":
    main()
