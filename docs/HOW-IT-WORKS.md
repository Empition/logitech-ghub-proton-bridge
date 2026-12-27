# How it works

For developers. Versions: G HUB 2026.8 (Electron 43 / Chromium 150), GE-Proton11-19, umu-launcher 1.4.

## Parts of G HUB

- `lghub_agent.exe`: talks to the devices (hidraw), stores the profiles, presses keys, follows the foreground window
- `lghub.exe`: the window (Electron)
- `lghub_updater.exe`: a service

## What breaks under Proton, and the repair

| # | Symptom | Cause | Repair |
|---|---|---|---|
| 1 | agent exits with `0xC0000135` | `MFSENSORGROUP.dll` does not exist in Wine | `src/mfsensorgroup.c`: one export that returns `E_NOTIMPL` |
| 2 | agent exits with code 3 | `ApiInformation.IsPropertyPresent("Windows.Devices.Lights.LampArray", "IsAvailable")` returns `E_NOTIMPL` | `src/apiinfo.c`, registered for that class in this prefix only: answers `false`, everything else goes to Proton's `wintypes.dll` |
| 3 | window empty, `launch-failed`, exit code 72 or 39 | Chromium's sandbox setup; 39 is `SBOX_ERROR_CANNOT_COPY_DATA_TO_CHILD` | `--disable-gpu --disable-gpu-sandbox --disable-features=RendererAppContainer,WinSboxNoFakeGdiInit,WinSboxZeroAppShim` |
| 4 | still 39 | agent and window came from two `umu-run` commands, so from two containers. The wineserver of the first one may not write into the processes of the second one (`process_vm_writev`) | both start from one `ghub-run.bat` |
| 5 | keys and macros reach only G HUB itself | `SendInput` stays inside the prefix | the key bridge |
| 6 | the game profile never becomes active | the agent sees only processes of its own wineserver | the signal programs |
| 7 | "Control" twice | `X11DRV_GetKeyNameText` uses X11 keysym names and cuts off `_L` and `_R` | `src/keynames.c`: own `GetKeyNameTextW` in the agent's import table, in memory |
| 8 | installer: "unable to remove this folder: C:\ProgramData\LGHUB" | the installer makes this folder when it opens and cannot delete it under Proton (sharing violation) | `ghub install` moves it away before you click INSTALL |
| 9 | installer shows "Installing" for ever | it waits for `lghub_agent.exe`, which cannot start before repairs 1 and 2 | `ghub install` sees this in the installer's log, closes it and adds our files |
| 10 | with several games, the profile of the wrong game | `settings.db` keeps a `processId` per game, and Wine gives the same few numbers out again at every start | `linux/processnumbers.py` removes them before each start |

Number 4 is the best explanation we have. We saw that one container works and two do not, and Wine's source fits, but we did not trace the refused call itself.

`--no-sandbox` is no way out: Chromium 150 then crashes with a null pointer in `AlternateDesktop::UpdateDesktopIntegrity`.

## The key bridge

```
G502 button > lghub_agent.exe > SendInput > keybridge.exe > 127.0.0.1 > keybridge.py > /dev/uinput > every program
```

- `keybridge.exe` sets `WH_KEYBOARD_LL` and `WH_MOUSE_LL` and handles only events with `LLKHF_INJECTED` / `LLMHF_INJECTED`. It swallows what it has passed on, so nothing arrives twice.
- Protocol, one line per event: `K scancode extended virtualkey down`, `B button down`, `W delta`, `H delta`, `P` (still here).
- The Python side listens on a random free port of 127.0.0.1. Port and a new 192-bit secret for each start are in `bridge.token` (mode 600).
- A lost connection releases all pressed keys, and `keybridge.exe` connects again. More than 400 events in one second stop the bridge.
- `VK_PACKET` (typed text) is left alone: characters are not keys. Injected mouse movement is not passed on.

## Automatic profiles

- `gamefocus.py` runs `xprop -root -spy _NET_ACTIVE_WINDOW` and reads `WM_CLASS`. For Proton games that is the program name in lower case.
- It creates `<signal>.on` for the program in front, and removes the others.
- `gamesignal.exe`, started under the name of each signal, sees its file and makes an invisible window the foreground window of the prefix. Its path is in the game's profile in G HUB, so G HUB switches.
- `desktop-signal.exe` is in no profile. It is needed because G HUB keeps the last profile when *nothing* is in front.
- Wine does not bring the same hidden window to the front a second time, so each switch makes a new one.
- Before each start, `processnumbers.py` removes `processId` from the games in `settings.db` (SQLite, table `data`, JSON in the column `file`), in one transaction. It never runs while `lghub_agent.exe` runs. The settings before the change are in `~/.local/share/ghub-proton-bridge/profile-backup`. To see that it is needed: with four games, the profile was wrong 3 times out of 4 for one of them; without the numbers it was right 10 times out of 10, over two starts.

## Icon and background start

- Logitech's own tray program is a WinUI 3 program. We did not try to repair it and use a small one of our own.
- `tray.exe` shows the icon. A click only writes an empty file: `show.window` (read by `ghub-run.bat`, opens the window) or `stop.all` (read by the `ghub` command, closes everything). It reads the picture from the installed `lghub.exe`.
- `iconarea.py` waits for the desktop's icon area before the icon starts: the D-Bus name `org.kde.StatusNotifierWatcher`, or an owner of the X11 selection `_NET_SYSTEM_TRAY_S0`. After 60 seconds the icon is tried anyway. GE-Proton announces the icon over D-Bus and repeats that when the desktop's service restarts. If the service is missing at the start, it takes the X11 way and stays there, that is why we wait.
- Every 20 seconds `ghub` looks whether `tray.exe` still runs and starts it again if not.
- After its menu closes, it gives the foreground back to the window before, so that the automatic profile stays right.
- `ghub start --background` writes `no.window`, and `ghub-run.bat` then starts only `lghub_agent.exe`, not the Electron window.
- `ghub start` compares our files in the prefix with the built ones and renews them after a new version or a G HUB update.

## Folders

| | |
|---|---|
| `~/.local/share/ghub-proton-bridge/prefix` | the Proton prefix with G HUB, its profiles and our helpers in `drive_c/ghub-proton-bridge` |
| `~/.config/ghub-proton-bridge/games.txt` | the games |
| `~/.local/share/applications/ghub-proton-bridge.desktop` | the start menu entry |
| `~/.config/autostart/ghub-proton-bridge.desktop` | only after `ghub autostart on` |

`GHUB_DATA=/some/folder ./ghub install ...` makes a separate installation that keeps everything in that folder. `PROTONPATH` chooses another Proton.

## Limits

- Games must run through X11/XWayland, which is the normal case for Proton. Native Wayland games are not recognised.
- Tested with KDE Plasma only.
- G HUB updates itself. If it removes our files, `ghub start` puts them back, but a new version can break something new.
