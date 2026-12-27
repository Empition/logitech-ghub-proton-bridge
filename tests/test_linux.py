"""Tests without G HUB, without a game and without /dev/uinput. Run: make test"""
import os
import json
import shutil
import socket
import sqlite3
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "linux"))
import gamefocus  # noqa: E402
import iconarea  # noqa: E402
import keybridge  # noqa: E402
import processnumbers  # noqa: E402
from evdev import ecodes as e  # noqa: E402


def read(path):
    with open(path) as f:
        return f.read()


class FakeDevice:
    def __init__(self):
        self.events = []

    def write(self, *event):
        self.events.append(event)

    def syn(self):
        pass


def bridge():
    return keybridge.Bridge(FakeDevice(), FakeDevice())


class IconArea(unittest.TestCase):
    def test_which_area_counts(self):
        yes, no, unknown = (lambda: True), (lambda: False), (lambda: None)
        self.assertTrue(iconarea.ready(yes, no, "KDE"))
        self.assertFalse(iconarea.ready(no, yes, "KDE"))              # on KDE, wait for the better one
        self.assertTrue(iconarea.ready(unknown, yes, "KDE"))          # nobody can ask D-Bus
        self.assertTrue(iconarea.ready(no, yes, "ubuntu:GNOME"))
        self.assertFalse(iconarea.ready(no, no, "XFCE"))

    def test_waits_and_gives_up(self):
        answers = [False, False, True]
        self.assertTrue(iconarea.wait(5, lambda: answers.pop(0), 0.01))
        begin = time.monotonic()
        self.assertFalse(iconarea.wait(0.2, lambda: False, 0.01))
        self.assertLess(time.monotonic() - begin, 1)

    def test_real_dbus(self):
        """With and without the service, on a D-Bus of its own."""
        if not shutil.which("dbus-run-session") or not any(map(shutil.which, iconarea.ASK)):
            self.skipTest("no D-Bus tools here")
        code = "import sys; sys.path.insert(0, %r); import iconarea; print(iconarea.dbus_area())" % os.path.join(ROOT, "linux")
        done = subprocess.run(["dbus-run-session", "--", sys.executable, "-c", code], capture_output=True, text=True, timeout=30)
        self.assertEqual(done.stdout.strip(), "False", done.stderr)


class Keys(unittest.TestCase):
    def test_left_and_right(self):
        self.assertEqual(keybridge.linux_key(0x1D, 0, 0xA2), e.KEY_LEFTCTRL)
        self.assertEqual(keybridge.linux_key(0x1D, 1, 0xA3), e.KEY_RIGHTCTRL)
        self.assertEqual(keybridge.linux_key(0x38, 1, 0xA5), e.KEY_RIGHTALT)

    def test_letters_numpad_and_special(self):
        self.assertEqual(keybridge.linux_key(35, 0, 72), e.KEY_H)
        self.assertEqual(keybridge.linux_key(0x47, 0, 0x67), e.KEY_KP7)
        self.assertEqual(keybridge.linux_key(0x47, 1, 0x24), e.KEY_HOME)
        self.assertEqual(keybridge.linux_key(0x45, 1, 0x90), e.KEY_NUMLOCK)
        self.assertEqual(keybridge.linux_key(0x45, 0, 0x13), e.KEY_PAUSE)
        self.assertEqual(keybridge.linux_key(0, 0, 0x7C), e.KEY_F13)

    def test_unknown_key_is_ignored(self):
        self.assertIsNone(keybridge.linux_key(0, 0, 0))
        self.assertIsNone(keybridge.linux_key(0x01, 1, 0))


class Protocol(unittest.TestCase):
    def test_key_button_and_wheel(self):
        b = bridge()
        for line in ("K 35 0 72 1", "K 35 0 72 0", "B 3 1", "B 3 0", "W -120", "H 30", "P", ""):
            self.assertTrue(b.handle(line))
        self.assertEqual(b.keyboard.events, [(e.EV_KEY, e.KEY_H, 1), (e.EV_KEY, e.KEY_H, 0)])
        self.assertEqual(b.mouse.events, [(e.EV_KEY, e.BTN_MIDDLE, 1), (e.EV_KEY, e.BTN_MIDDLE, 0),
                                          (e.EV_REL, e.REL_WHEEL, -1), (e.EV_REL, e.REL_HWHEEL, 1)])

    def test_nothing_stays_pressed(self):
        b = bridge()
        b.handle("K 29 0 162 1")
        b.release_all()
        self.assertEqual(b.keyboard.events[-1], (e.EV_KEY, e.KEY_LEFTCTRL, 0))
        self.assertFalse(b.down)

    def test_flood_is_stopped(self):
        b = bridge()
        self.assertFalse(all(b.handle("K 35 0 72 1") for _ in range(keybridge.LIMIT + 1)))


class Connection(unittest.TestCase):
    def setUp(self):
        self.server = socket.socket()
        self.server.bind(("127.0.0.1", 0))
        self.server.listen(2)
        self.bridge = bridge()
        threading.Thread(target=keybridge.serve, args=(self.server, "right", self.bridge), daemon=True).start()

    def talk(self, text):
        with socket.create_connection(self.server.getsockname(), timeout=5) as c:
            c.sendall(text.encode())
            c.shutdown(socket.SHUT_WR)
            try:
                c.recv(1)  # returns when the bridge has closed the connection
            except OSError:
                pass

    def test_wrong_secret_presses_nothing(self):
        self.talk("wrong\nK 35 0 72 1\n")
        self.talk("\nK 35 0 72 1\n")
        self.assertEqual(self.bridge.keyboard.events, [])

    def test_right_secret_works_and_releases(self):
        self.talk("right\nK 35 0 72 1\n")
        self.talk("wrong\n")  # served one after the other: now the first one is finished
        self.assertEqual(self.bridge.keyboard.events, [(e.EV_KEY, e.KEY_H, 1), (e.EV_KEY, e.KEY_H, 0)])

    def test_nonsense_does_not_end_the_bridge(self):
        self.talk("right\nK a b c d\n")
        self.talk("right\nK 35 0 72 1\n")
        self.talk("wrong\n")
        self.assertEqual(len(self.bridge.keyboard.events), 2)


class ProcessNumbers(unittest.TestCase):
    SETTINGS = {"applications": {"applications": [
        {"applicationId": "desktop", "name": "Desktop"},
        {"applicationId": "a", "name": "Spiel ăü", "processId": 1980, "userPaths": ["C:\\x\\A-signal.exe"]},
        {"applicationId": "b", "name": "B", "processId": 1964}]}, "profiles": {"profiles": [{"id": "a", "processId": "stays"}]}, "x": 1.5}

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.db, self.backup = self.folder.name + "/settings.db", self.folder.name + "/backup"

    def write(self, content):
        c = sqlite3.connect(self.db)
        with c:
            c.execute("CREATE TABLE data(_id INTEGER PRIMARY KEY, file BLOB NOT NULL)")
            c.execute("INSERT INTO data(file) VALUES (?)", (content,))
        c.close()

    def content(self, path=None):
        c = sqlite3.connect(path or self.db)
        try:
            return c.execute("SELECT file FROM data").fetchone()[0]
        finally:
            c.close()

    def test_only_the_numbers_go(self):
        self.write(json.dumps(self.SETTINGS, indent=2, ensure_ascii=False).encode())
        self.assertEqual(processnumbers.forget(self.db, self.backup), 2)
        expected = json.loads(json.dumps(self.SETTINGS))
        for game in expected["applications"]["applications"]:
            game.pop("processId", None)
        self.assertIsInstance(self.content(), bytes)
        self.assertEqual(self.content(), json.dumps(expected, indent=2, ensure_ascii=False).encode())
        self.assertEqual(json.loads(self.content(self.backup + "/settings.db")), self.SETTINGS)
        self.assertEqual(processnumbers.forget(self.db, self.backup), 0)

    def test_strange_files_are_left_alone(self):
        self.assertEqual(processnumbers.forget(self.db, self.backup), 0)          # no G HUB settings yet
        self.assertFalse(os.path.exists(self.db))
        for content in (b"not json", b"[]", b'{"applications": 5}'):
            if os.path.exists(self.db):
                os.remove(self.db)
            self.write(content)
            answer = subprocess.run([sys.executable, processnumbers.__file__, self.db, self.backup], capture_output=True, text=True)
            self.assertEqual(answer.returncode, 0, answer.stderr)
            self.assertEqual(self.content(), content)


class Files(unittest.TestCase):
    def test_token_is_private(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "bridge.token")
            for _ in range(2):  # also when an old one is there
                keybridge.write_token(path, 1234, "abc")
            self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
            self.assertEqual(read(path), "1234 abc\n")

    def test_games_and_switching(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "games.txt")
            with open(path, "w") as f:
                f.write("# a comment = no\nRDR2.exe = RDR2-signal\nOther Game.exe=Other_Game-signal\n")
            games = gamefocus.read_games(path)
            self.assertEqual(games, {"rdr2.exe": "RDR2-signal", "other game.exe": "Other_Game-signal"})
            signals = set(games.values()) | {gamefocus.DESKTOP}
            gamefocus.switch(d, signals, "RDR2-signal")
            gamefocus.switch(d, signals, gamefocus.DESKTOP)
            self.assertEqual([x for x in os.listdir(d) if x.endswith(".on")], ["desktop-signal.on"])

    def test_nothing_left_behind(self):
        """When G HUB is closed, the xprop that gamefocus.py started must end too."""
        with tempfile.TemporaryDirectory() as d:
            fake, pid = os.path.join(d, "xprop"), os.path.join(d, "pid")
            with open(fake, "w") as f:
                f.write(f"#!/bin/sh\necho $$ > {pid}.new; mv {pid}.new {pid}\nexec sleep 30\n")
            os.chmod(fake, 0o755)
            p = subprocess.Popen([sys.executable, os.path.join(ROOT, "linux/gamefocus.py"), d, os.path.join(d, "games.txt")],
                                 env={**os.environ, "PATH": d + ":" + os.environ["PATH"]})
            for _ in range(100):
                if os.path.exists(pid):
                    break
                time.sleep(0.05)
            time.sleep(0.2)
            p.terminate()
            p.wait(5)
            for _ in range(20):
                if not os.path.exists(f"/proc/{read(pid).strip()}"):
                    return
                time.sleep(0.1)
            os.kill(int(read(pid)), 9)
            self.fail("xprop is still running")


class Command(unittest.TestCase):
    def run_ghub(self, folder, *args, **env):
        return subprocess.run([os.path.join(ROOT, "ghub"), *args], capture_output=True, text=True,
                              env={**os.environ, "GHUB_DATA": folder, **env})

    def test_add_game(self):
        with tempfile.TemporaryDirectory() as d:
            helpers = os.path.join(d, "prefix/drive_c/ghub-proton-bridge")
            os.makedirs(helpers)
            os.makedirs(os.path.join(d, "config"))
            for _ in range(2):  # a second time changes nothing
                self.assertEqual(self.run_ghub(d, "add-game", "My Game.exe").returncode, 0)
            self.assertEqual(read(os.path.join(d, "config/games.txt")), "My Game.exe = My_Game-signal\n")
            self.assertTrue(os.path.exists(os.path.join(helpers, "My_Game-signal.exe")))
            for bad in ("../x.exe", "game", "a;b.exe", ""):
                self.assertNotEqual(self.run_ghub(d, "add-game", bad).returncode, 0, bad)

    def test_start_without_installation(self):
        with tempfile.TemporaryDirectory() as d:
            r = self.run_ghub(d, "start")
            self.assertEqual(r.returncode, 1)
            self.assertIn("not installed", r.stderr)

    def test_autostart_icon_and_version(self):
        with tempfile.TemporaryDirectory() as d:
            home = {"XDG_CONFIG_HOME": os.path.join(d, "conf ig")}
            entry = os.path.join(d, "conf ig/autostart/ghub-proton-bridge.desktop")
            self.assertEqual(self.run_ghub(d, "autostart", "on", **home).returncode, 1)     # not installed yet
            program = os.path.join(d, "prefix/drive_c/Program Files/LGHUB")
            os.makedirs(program)
            open(os.path.join(program, "lghub.exe"), "w").close()
            self.assertEqual(self.run_ghub(d, "autostart", "on", **home).returncode, 0)
            self.assertIn(f'Exec=env "GHUB_DATA={d}" "{ROOT}/ghub" start --login\n', read(entry))
            self.assertIn("is on", self.run_ghub(d, "autostart", **home).stdout)
            self.run_ghub(d, "autostart", "off", **home)
            self.assertFalse(os.path.exists(entry))
            self.run_ghub(d, "icon", "off")
            self.assertTrue(os.path.exists(os.path.join(d, "config/no-icon")))
            self.run_ghub(d, "icon", "on")
            self.assertFalse(os.path.exists(os.path.join(d, "config/no-icon")))
            self.assertRegex(self.run_ghub(d, "version").stdout, r"^Logitech GHub Proton Bridge \d+\.\d+(\.\d+)?\n$")


if __name__ == "__main__":
    unittest.main()
