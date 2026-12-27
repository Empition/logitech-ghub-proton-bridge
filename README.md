# Logitech GHub Proton Bridge 🖱️⌨️

**The real Logitech G HUB, working on Linux.** Your mouse buttons, macros, lighting, and a different profile for each game.

> Unofficial fan project. Not made, approved or supported by Logitech.

Logitech makes G HUB only for Windows and Mac. This project makes the Windows version run on Linux and repairs what does not work there by itself.

## What you get

- Your **special buttons work inside your games**, not only on the desktop.
- G HUB **changes the profile by itself** when you start playing, and back when you stop.
- You set up your **lighting**, as on Windows.
- Clear names: **Left Ctrl** and **Right Ctrl**, instead of twice "Control".
- An **icon next to the clock** shows that G HUB is running, also when its window is closed.
- If you like, G HUB **starts by itself** when you sign in.

## How it works, in one picture

![Without this project the game gets nothing. With it, a bridge passes G HUB's keys to the game.](docs/how-the-buttons-work.svg)

And your profile follows what you are doing:

![Game in front: game profile. Anything else in front: desktop profile.](docs/automatic-profile.svg)

The icon next to the clock:

![Left click opens the G HUB window. Right click shows a small menu with Close completely.](docs/icon.svg)

## Is it for me?

You need:

- a **Linux PC** and a **Logitech G** mouse or keyboard
- about **15 minutes**. You copy a few commands, you do not need to understand them

> **Beta.** So far used on one real PC only: Nobara 44 with KDE Plasma 6.8, a G502 HERO mouse, a G513 keyboard and the game Red Dead Redemption 2. The complete installation was tested from zero there. It may need changes on other systems. Please [tell us](CONTRIBUTING.md) what works for you.

## Install

![Four steps: get the parts, get this project, get G HUB from Logitech, install and start](docs/install-steps.svg)

**New to this?** Follow the [easy guide, step by step](docs/EASY-GUIDE.md). It explains every step and what to do if something goes wrong.

**Short version** for Fedora and Nobara:

```bash
sudo dnf install git make umu-launcher mingw64-gcc python3-evdev xprop
git clone https://github.com/Empition/logitech-ghub-proton-bridge ~/ghub-proton-bridge
cd ~/ghub-proton-bridge
./ghub check
./ghub install ~/Downloads/lghub_installer.exe
./ghub start
```

When the terminal says **NOW click INSTALL**, click it in Logitech's window. For automatic profiles, tick **Profiles > Enable profile switching** in G HUB.

You also need **GE-Proton11-19** and `lghub_installer.exe` from [Logitech's website](https://www.logitechg.com/innovation/g-hub.html). `./ghub check` tells you what is still missing.

## Good to know

- **Close the G HUB window while you play.** Your buttons keep working, and your PC has about 2 GB more free memory.
- **Start it together with Linux:** type `./ghub autostart on`. It then starts without its window, 25 seconds after you sign in. `./ghub autostart off` ends that.
- **It hardly uses your processor:** about 0.5 % on our PC. The graphics card had the same load with and without it.
- **Online games:** one button for one key is normally fine. **Macros that repeat or play by themselves can break the rules of a game and cost you your account.** Use them in single player.
- **Your profiles** are in `~/.local/share/ghub-proton-bridge`. Include that folder in your backup.

## What works and what does not

| | |
|---|---|
| Buttons in games, automatic profiles, clear key names | ✅ works |
| Lighting | ✅ works (seen on the G513) |
| Icon next to the clock, starting together with Linux | ✅ works (KDE Plasma). ❔ not tested on other desktops |
| Short macros (double click, key combinations) | ❔ should work, please report |
| Long macros | ❔ not tested |
| Wireless devices, headsets, webcams, wheels | ❔ not tested |
| Macros that write whole texts | ❌ work only inside G HUB |
| Signing in to a Logitech account | ❌ the browser does not come back to G HUB. You do not need an account |

---

# For IT professionals

Don't trust it, check it. About 750 lines of source code, **no ready-made programs, no Logitech files**, no telemetry. The Windows parts are built on your PC with MinGW.

| Document | Content |
|---|---|
| [How it works](docs/HOW-IT-WORKS.md) | what is broken under Proton and why, and how each part repairs it |
| [How to verify it](docs/VERIFY.md) | what each file touches, and how to check that it cannot read what you type |
| [Reporting a security problem](SECURITY.md) | privately, please |
| [Contributing](CONTRIBUTING.md) | what helps most |
| [Changelog](CHANGELOG.md) | versions |

**In one paragraph:** G HUB runs in its own prefix under GE-Proton through `umu-run`, with hidraw access for the Logitech devices. Two small stand-in DLLs let `lghub_agent.exe` start. Both parts of G HUB start in one container, with three Chromium features off. A low-level hook in the prefix takes only *injected* input and hands it over loopback TCP to a Python process that owns a uinput keyboard and mouse. A second Python process follows `_NET_ACTIVE_WINDOW` and lets a stand-in process become the foreground window inside the prefix, so that G HUB's own profile switching works.

No file of G HUB is changed on disk and no protection is bypassed: G HUB's check of who may talk to its main part stays as it is.

It was written with Claude and has **not** had an independent security review. If you can do one, please do.

### Commands

```text
./ghub check               what is missing?
./ghub install FILE        install G HUB with Logitech's installer
./ghub start | stop        start or show the window | close everything
./ghub start --background  start without the window
./ghub autostart on | off  start by itself when you sign in, or not
./ghub icon on | off       the icon next to the clock
./ghub add-game Game.exe   prepare a game for the automatic profile
./ghub status              what is running, which games are known
./ghub update              put our files in again
./ghub version             which version of this project
```

### Measured load

Beside Red Dead Redemption 2, 20 seconds each, Ryzen 7 5800X (16 threads), memory as PSS:

| | Processor | Memory |
|---|---|---|
| G HUB with its window | about 0.5 % | about 3.0 GB |
| G HUB, window closed | about 0.4 % | about 0.6 GB |
| of that, the parts of this project | 0.02 % | 0.1 GB |

Frames per second were not compared in a fixed scene.

---

## Licence

**Free for the community. Not for sale.**

- You may use it, read the code, change it, improve it and share it, for free.
- **Nobody may sell it**, or sell a product or service that is mainly this program.
- **One exception:** Logitech may use it in its own products, and may sell it.
- No warranty.

The [full licence](LICENSE) is the MIT License with the Commons Clause and a permission for Logitech. Because it forbids selling, it is officially "source available" and not "open source".

Made by [Empition](https://github.com/Empition) with Claude. Independent project, not made, approved or supported by Logitech. Logitech, Logitech G and G HUB are trademarks of Logitech, used here only to say what this project works with.
