#!/usr/bin/env python3
"""Waits until the desktop has a place for the icon next to the clock, at most for the given number of seconds.

G HUB can start together with Linux, before the desktop is ready. The icon would then be a small loose window. There are two
kinds of icon areas: programs announce their icon over D-Bus (KDE and others), or the X11 icon area takes it (the older way).
It only asks whether they are there. If there is none, for example on GNOME without an extension, the icon is tried anyway.
"""
import ctypes
import ctypes.util
import os
import shutil
import subprocess
import sys
import time

WATCHER = "org.kde.StatusNotifierWatcher"
ASK = {
    "gdbus": ["call", "--session", "-d", "org.freedesktop.DBus", "-o", "/org/freedesktop/DBus", "-m", "org.freedesktop.DBus.NameHasOwner", WATCHER],
    "busctl": ["--user", "call", "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "NameHasOwner", "s", WATCHER],
    "dbus-send": ["--session", "--print-reply", "--dest=org.freedesktop.DBus", "/org/freedesktop/DBus",
                  "org.freedesktop.DBus.NameHasOwner", "string:" + WATCHER],
}


def dbus_area():
    """True or False, or None if nobody can say it."""
    for tool, arguments in ASK.items():
        if shutil.which(tool):
            try:
                done = subprocess.run([tool, *arguments], capture_output=True, text=True, timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if done.returncode == 0:
                return "true" in done.stdout
    return None


def x11_area():
    try:
        x = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XInternAtom.restype = x.XGetSelectionOwner.restype = ctypes.c_ulong
        display = ctypes.c_void_p(x.XOpenDisplay(None))
        if not display:
            return False
        name = b"_NET_SYSTEM_TRAY_S%d" % x.XDefaultScreen(display)
        owner = x.XGetSelectionOwner(display, ctypes.c_ulong(x.XInternAtom(display, name, 0)))
        x.XCloseDisplay(display)
        return bool(owner)
    except (OSError, AttributeError):
        return False


def ready(dbus=dbus_area, x11=x11_area, desktop=None):
    desktop = os.environ.get("XDG_CURRENT_DESKTOP", "") if desktop is None else desktop
    area = dbus()
    if area:
        return True
    if area is False and "KDE" in desktop.upper().split(":"):    # KDE has both kinds, the better one can come a little later
        return False
    return x11()


def wait(seconds, check=ready, step=1.0):
    parent, end = os.getppid(), time.monotonic() + seconds
    while not check():
        if time.monotonic() >= end or os.getppid() != parent:    # or G HUB was closed meanwhile
            return False
        time.sleep(step)
    return True


if __name__ == "__main__":
    if not wait(float(sys.argv[1])):
        print("The desktop reports no place for the icon next to the clock. Trying it anyway.")
