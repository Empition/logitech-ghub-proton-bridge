#!/usr/bin/env python3
"""Linux side of the key bridge: a virtual keyboard and mouse for the buttons and macros of G HUB.

It listens on 127.0.0.1 only (this PC), on a free port, and only to a program that knows the secret of this start.
Port and secret are in bridge.token, readable only by you. It cannot see what you type: src/keybridge.c sends only
keys that G HUB itself makes. Nothing is saved and nothing goes to the internet.
"""
import os
import secrets
import socket
import sys
import time

from evdev import UInput, ecodes as e

EXTENDED = {  # Windows scan codes with the "extended" flag. All others are the same numbers on Linux.
    0x1C: e.KEY_KPENTER, 0x1D: e.KEY_RIGHTCTRL, 0x35: e.KEY_KPSLASH, 0x36: e.KEY_RIGHTSHIFT, 0x37: e.KEY_SYSRQ,
    0x38: e.KEY_RIGHTALT, 0x45: e.KEY_NUMLOCK, 0x47: e.KEY_HOME, 0x48: e.KEY_UP, 0x49: e.KEY_PAGEUP, 0x4B: e.KEY_LEFT,
    0x4D: e.KEY_RIGHT, 0x4F: e.KEY_END, 0x50: e.KEY_DOWN, 0x51: e.KEY_PAGEDOWN, 0x52: e.KEY_INSERT, 0x53: e.KEY_DELETE,
    0x5B: e.KEY_LEFTMETA, 0x5C: e.KEY_RIGHTMETA, 0x5D: e.KEY_COMPOSE,
}
BY_NAME = {  # Windows virtual keys whose scan code is not reliable
    0x13: e.KEY_PAUSE, 0x90: e.KEY_NUMLOCK, 0xAD: e.KEY_MUTE, 0xAE: e.KEY_VOLUMEDOWN, 0xAF: e.KEY_VOLUMEUP,
    0xB0: e.KEY_NEXTSONG, 0xB1: e.KEY_PREVIOUSSONG, 0xB2: e.KEY_STOPCD, 0xB3: e.KEY_PLAYPAUSE,
    **{0x7C + i: e.KEY_F13 + i for i in range(12)},
}
BUTTONS = {1: e.BTN_LEFT, 2: e.BTN_RIGHT, 3: e.BTN_MIDDLE, 4: e.BTN_SIDE, 5: e.BTN_EXTRA}
LIMIT = 400  # events per second; more means something is wrong, so stop


def linux_key(scan, extended, virtual_key):
    """Linux key code for a Windows key, or None."""
    if virtual_key in BY_NAME:
        return BY_NAME[virtual_key]
    if extended:
        return EXTENDED.get(scan)
    return scan if 0 < scan < 0x59 else None


class Bridge:
    def __init__(self, keyboard, mouse):
        self.keyboard, self.mouse, self.down, self.times = keyboard, mouse, set(), []

    def press(self, device, code, value):
        device.write(e.EV_KEY, code, value)
        device.syn()
        (self.down.add if value else self.down.discard)((device, code))

    def release_all(self):
        for device, code in list(self.down):
            self.press(device, code, 0)

    def handle(self, line):
        """One line of the protocol. False = too many events, stop."""
        kind, *numbers = line.split() or ["P"]
        if kind == "P":  # "still here"
            return True
        now = time.monotonic()
        self.times = [t for t in self.times if now - t < 1] + [now]
        if len(self.times) > LIMIT:
            return False
        n = [int(x) for x in numbers]
        if kind == "K" and len(n) == 4:
            code = linux_key(n[0], n[1], n[2])
            if code:
                self.press(self.keyboard, code, 1 if n[3] else 0)
        elif kind == "B" and len(n) == 2 and n[0] in BUTTONS:
            self.press(self.mouse, BUTTONS[n[0]], 1 if n[1] else 0)
        elif kind in ("W", "H") and len(n) == 1 and n[0]:
            steps = round(n[0] / 120) or (1 if n[0] > 0 else -1)
            self.mouse.write(e.EV_REL, e.REL_WHEEL if kind == "W" else e.REL_HWHEEL, max(-10, min(10, steps)))
            self.mouse.syn()
        return True


def write_token(path, port, secret):
    if os.path.exists(path):
        os.remove(path)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        f.write(f"{port} {secret}\n")


def serve(server, secret, bridge):
    while True:
        client, _ = server.accept()
        client.settimeout(10)  # only for the secret
        try:
            with client, client.makefile("r") as lines:
                if not secrets.compare_digest(lines.readline(100).strip().encode(), secret.encode()):
                    print("connection refused: wrong secret", flush=True)
                    continue
                client.settimeout(None)  # a busy PC must not end the bridge; a closed program ends the connection
                print("G HUB connected", flush=True)
                while line := lines.readline(100):
                    if not bridge.handle(line):
                        print("too many keys in one second, stopped", flush=True)
                        return
        except (OSError, ValueError) as error:
            print("connection ended:", error, flush=True)
        finally:
            bridge.release_all()


def main():
    keyboard = UInput({e.EV_KEY: sorted(set(range(1, 0x59)) | set(EXTENDED.values()) | set(BY_NAME.values()))},
                      name="G HUB bridge keyboard")
    mouse = UInput({e.EV_KEY: list(BUTTONS.values()), e.EV_REL: [e.REL_X, e.REL_Y, e.REL_WHEEL, e.REL_HWHEEL]},
                   name="G HUB bridge mouse")
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(2)
    secret = secrets.token_hex(24)
    write_token(os.path.join(sys.argv[1], "bridge.token"), server.getsockname()[1], secret)
    print("ready", flush=True)
    serve(server, secret, Bridge(keyboard, mouse))


if __name__ == "__main__":
    main()
