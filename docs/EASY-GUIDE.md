# Easy guide

For everybody. You do not need to know Linux commands: you copy them, paste them, press Enter.

![The four steps](install-steps.svg)

**How to use a command:** open the program **Konsole** or **Terminal** from your start menu. Copy the grey text from this page, paste it with **Ctrl + Shift + V** and press **Enter**. If it asks for your password, type it and press Enter. You see nothing while you type, that is normal.

## Step 1: get the parts

**Fedora or Nobara:**

```bash
sudo dnf install git make umu-launcher mingw64-gcc python3-evdev xprop
```

**Another Linux:** go on with step 2. The command `./ghub check` then tells you the names of the parts.

You also need **GE-Proton11-19**, the program that runs Windows programs:

1. Install **ProtonUp-Qt** from your software centre and open it.
2. Click **Add version**, choose **GE-Proton** and the version **GE-Proton11-19**, then **Install**.

## Step 2: get this project

```bash
git clone https://github.com/Empition/logitech-ghub-proton-bridge ~/ghub-proton-bridge
cd ~/ghub-proton-bridge
./ghub check
```

You see a list. **Everything says OK?** Go on. **Something says MISSING?** The line tells you what to install. Then type `./ghub check` again.

## Step 3: get G HUB from Logitech

Open [Logitech's G HUB page](https://www.logitechg.com/innovation/g-hub.html) and download the **Windows** version. The file is called `lghub_installer.exe` and is in your Downloads folder.

Take it only from Logitech, never from another page.

## Step 4: install and start

```bash
cd ~/ghub-proton-bridge
./ghub install ~/Downloads/lghub_installer.exe
```

Is your Downloads folder called something else? Type `./ghub install ` with a space at the end, then drag the file into the window.

1. Logitech's installer opens. **Wait** until the terminal says **NOW click INSTALL**. This takes about a minute.
2. Click **INSTALL** and wait. Logitech's window shows "Installing" and closes by itself after one or two minutes.
3. When the terminal says **Done**, open your start menu and click **Logitech G HUB**.
4. The first start needs about 30 seconds.

5. G HUB asks two questions. You may say no to both: click **NO, THANKS**, then take the tick out of the marketing box and click **CONFIRM**. If a page about new features appears, close it with the X.

**Your mouse and keyboard are in the window? You did it.** 🎉

## Set up a game

![The profile follows the window in front](automatic-profile.svg)

You do this once for each game. The example is Red Dead Redemption 2.

1. **Find the program name of the game.** It is the file ending in `.exe` in the folder of the game, here `RDR2.exe`.
2. In the terminal:
   ```bash
   cd ~/ghub-proton-bridge
   ./ghub add-game RDR2.exe
   ```
   It answers with a file name, here `C:\ghub-proton-bridge\RDR2-signal.exe`. Copy it.
3. In G HUB click **Profiles**, then **ADD GAMES & APPS**, then **BROWSE**.
4. Paste the file name into the field **File name** and click **Open**, then **ADD**. G HUB shows the game as `RDR2-signal`, that is right.
5. **Important, only once:** on the same page, bottom left, tick **Enable profile switching**. On a new installation it is off.
6. Click **Devices**, then your mouse. Choose the game at the top right and set your buttons.

**Test it:** start the game and switch between the game and G HUB. The name at the top right of G HUB changes.

## Every day

- **Start:** start menu > **Logitech G HUB**. Click it again to see the window again.
- **While you play:** close the window with the X. Your buttons keep working.
- **The G icon next to the clock** shows that G HUB is running. Click it to see the window again. Right-click it > **Close completely** to stop everything.
- **You can also close it completely here:** right-click **Logitech G HUB** in the start menu > **Close G HUB completely**. Your special buttons then stop working.

![Left click opens the window, right click shows the menu](icon.svg)

**Shall G HUB start by itself when you sign in?** Type this once:

```bash
~/ghub-proton-bridge/ghub autostart on
```

It starts 25 seconds after you sign in, without its window. You see the icon next to the clock. To end this, type the same with `off`. In KDE you also find it in **System Settings > Autostart**.

## If something goes wrong

| What you see | What to do |
|---|---|
| `MISSING virtual keyboard` | Install the package `steam-devices` (on Arch: `steam`) and restart the PC. |
| The installer says "Installation failed" | You clicked INSTALL too early. Click **EXIT**, type the install command again and wait for **NOW click INSTALL**. |
| G HUB does not start after an update of G HUB | Type `./ghub stop`, then `./ghub update`, then start it again. |
| The profile does not change | In G HUB under **Profiles**, is **Enable profile switching** ticked? Type `./ghub status`. Is the name of your game right? Is the file name in G HUB right? |
| The profile of **another** game appears | You have version 0.1.1 or older. [Get a new version](#get-a-new-version). |
| A button does nothing in the game | Does it work in a text program? Then look into the settings of the game: which key does it want? For example, Left Ctrl and Right Ctrl are different keys. |
| No icon next to the clock | Some desktops, such as GNOME, have no place for such icons unless you add an extension. G HUB works without it. |
| A small separate window with only the icon | Your desktop has no place for the icon. Type `./ghub icon off`, then `./ghub stop`, and start G HUB again. |
| Something else | [Tell us](../CONTRIBUTING.md) what you did and what you saw, and what `./ghub version` answers. |

## Get a new version

```bash
~/ghub-proton-bridge/ghub stop
cd ~/ghub-proton-bridge
git pull
./ghub update
```

Your profiles stay as they are.

## Remove it

1. Type `~/ghub-proton-bridge/ghub autostart off` and then `~/ghub-proton-bridge/ghub stop`
2. Delete these folders. **Your G HUB profiles are in the first one**, so copy it if you want to keep them:
   - `~/.local/share/ghub-proton-bridge`
   - `~/.config/ghub-proton-bridge`
   - `~/ghub-proton-bridge`
3. Delete the file `~/.local/share/applications/ghub-proton-bridge.desktop`

## Is it safe?

- It never reads what you type. It only passes on the keys that G HUB presses for you.
- Our parts do not use the internet. G HUB itself does, as on Windows.
- Everything is open to read, and others can check it. [Here is how](VERIFY.md).
