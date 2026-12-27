# How to check this project

No ready-made programs are in this repository, only source code. `make` builds the five Windows files on your PC.

## What each file does

| File | Runs | What it does | What it touches |
|---|---|---|---|
| `ghub` | Linux | install, start, stop, add games | its own folder and settings folder |
| `linux/keybridge.py` | Linux | virtual keyboard and mouse for G HUB's buttons | `/dev/uinput`, 127.0.0.1 |
| `linux/gamefocus.py` | Linux | sees which program is in front | reads the window's program name, writes empty `.on` files in the G HUB folder |
| `linux/processnumbers.py` | Linux | before each start: removes old process numbers from G HUB's settings | `settings.db` of G HUB, copy in `profile-backup` |
| `linux/iconarea.py` | Linux | at the start: waits until the desktop has a place for the icon | nothing, it only asks the desktop |
| `src/keybridge.c` | Proton | passes G HUB's keys to `keybridge.py` | 127.0.0.1 |
| `src/gamesignal.c` | Proton | invisible window that stands for a game | nothing else |
| `src/tray.c` | Proton | the icon next to the clock, writes a small file when you click it | nothing else |
| `src/apiinfo.c` | Proton | answers "no" to "does this Windows have ...?" | nothing else |
| `src/mfsensorgroup.c` | Proton | stand-in for a missing Windows file | nothing else |
| `src/keynames.c` | Proton | clear key names | one entry in G HUB's memory, no file |

## The question that matters: can it read what I type?

`src/keybridge.c` uses a Windows keyboard hook, the same method a key logger would use. So look at it closely:

- **Only keys made by a program:** `if (code == HC_ACTION && (k->flags & LLKHF_INJECTED))`. Keys from a real keyboard do not have this flag and are not looked at.
- **It runs inside the G HUB Proton folder.** What you type in Linux programs or in games never gets there.
- **Tested:** in a test window under Wine we typed `h e l l o` and Ctrl. The window got all six keys, the bridge got nothing.
- **Nothing is written to a file**, and the only connection is to `127.0.0.1`, this PC.
- The Linux side accepts only the program that knows the secret of this start. The secret is in a file that only you can read.

## Check it yourself

1. **Read the source:** `wc -l ghub src/*.c linux/*.py windows/*.bat`. It is short.
2. **Look for connections:** `grep -nE "socket|connect|bind|http" -r ghub src linux`
   You find one server, on `127.0.0.1`, one program that connects to it (`src/keybridge.c`, address `INADDR_LOOPBACK` = this PC), and Logitech's web address in a help text.
3. **Look at it running:** `ss -ltnp | grep python3` shows the bridge on `127.0.0.1` only.
   G HUB itself does talk to Logitech, as on Windows.
4. **Build and test:** `make test`
5. **Same source, same files:** `make clean; make; sha256sum build/*` gives the same numbers each time with the same compiler version.
6. **No Logitech files here:** `git ls-files`

## Before you use a changed copy

Compare it with this repository first. Never use a copy that brings ready-made `.exe` or `.dll` files.
