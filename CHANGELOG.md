# Changelog

## 0.1.2

- Repaired: with **two or more games**, G HUB could show the profile of the wrong game. G HUB remembers a process number for each game, and under Proton an old number can belong to another game after a restart. `ghub start` now removes these old numbers from G HUB's settings before G HUB opens. Nothing else in the settings changes, and a copy of the settings is made first.
- Two new tests for this.

**With only one game** you were not affected. To update: [Get a new version](docs/EASY-GUIDE.md#get-a-new-version).

## 0.1.1

- New: an **icon next to the clock** while G HUB runs, also when its window is closed. Left click: open. Right click: close completely. `ghub icon off` hides it.
- New: `ghub autostart on` starts G HUB by itself when you sign in, without its window.
- New: `ghub start --background` starts it without its window. `ghub version` shows the version.
- Better: after a new version of this project, `ghub start` puts the new files into place by itself.
- Repaired: a small helper program (`xprop`) stayed open after G HUB was closed, and could block the next automatic start.
- New name: Logitech GHub Proton Bridge. Licence: Logitech is allowed to sell it, nobody else.

## 0.1

First version: G HUB window, key bridge, automatic profiles, clear key names, start menu entry.
