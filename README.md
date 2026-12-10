# RigPlay

[![Download for Windows](https://img.shields.io/github/v/release/Tornik73/rigplay?label=Download%20RigPlay.exe&logo=windows)](https://github.com/Tornik73/rigplay/releases/latest)
[![Support on Ko-fi](https://img.shields.io/badge/Support-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/yehorkotelevets)

Turn an Android phone or an iPhone into a **sim racing button box** with a CarPlay-style interface.
A small Python server runs on your Windows PC; the phone connects over Wi‑Fi and every tap becomes a key press in the game. It also shows what's playing on the PC and controls the volume of the PC, the game and YouTube separately.

![Stage page of the AC Rally app](docs/screenshots/stage.png)

| Home screen | Now playing | Per-app volume |
|---|---|---|
| ![Home](docs/screenshots/home.png) | ![Music](docs/screenshots/music.png) | ![Sound](docs/screenshots/sound.png) |

## Features

- **One app per game**: AC Rally, GT3 and Music come preconfigured. A CarPlay-like dock shows the three most recently used apps, and the Home screen lists all of them.
- **Big touch tiles**: buttons, toggles that light up when on, an ENGINE START button you hold to crank, and − / + tiles for TC, ABS, brake bias and similar settings.
- **Safety for critical controls**: a guarded control (e.g. Ignition) needs a second tap within 3 seconds.
- **Macros**: one tap runs a key sequence. For example, Restart opens the pause menu, walks down to *Restart* and confirms it.
- **Now playing**: cover art, title and artist, with progress and seeking for any player Windows knows about (Spotify, YouTube or Yandex Music in a browser, Apple Music, VLC…). Animations are in the style of Apple Music.
- **Volume**: separate sliders for the PC, the game and the browser, the same as in the Windows Volume mixer.
- **Works in the browser** or installed as a full-screen landscape app (PWA), on Android and iPhone. An optional Android wrapper app is included.
- **No drivers needed**: presses are sent as real keyboard scan codes, so they work whatever input language is active. vJoy is optional.
- **Layout editor on the phone**: add, move, resize and delete tiles, pages and apps without touching JSON. Every save is backed up.
- **Game presets**: share a layout for a game as one small JSON file, or add one from the `presets` folder in two taps.
- **Desktop app**: `RigPlay.exe` from [Releases](https://github.com/Tornik73/rigplay/releases/latest), no Python needed. Its window shows a QR code; scan it and you're connected.
- **Auto-reload**: edit the config and the layout reloads at once; the phone reconnects on its own.

## How it works

```
 Phone (browser / installed app)  ──Wi‑Fi, WebSocket──▶  server.py on the PC  ──▶  key presses / vJoy  ──▶  game
                                  ◀── now playing, volume levels ───┘            └─▶  Windows media & volume mixer
```

## Requirements

- Windows 10 or 11 on the PC that runs the game
- An Android phone with Chrome, or an iPhone with Safari (iOS 16.4 or newer), on the same network as the PC
- Only when running from source: Python 3.10 or newer ([python.org](https://www.python.org/downloads/)); tick **Add python.exe to PATH** during setup

## Quick start (desktop app)

1. Download **RigPlay-Setup.exe** from the [latest release](https://github.com/Tornik73/rigplay/releases/latest) and run it: **Next → Install**. Windows may show *"Windows protected your PC"* because the app isn't code-signed: click **More info → Run anyway**.
2. The installer adds a Windows Firewall rule for RigPlay, a Start menu (and desktop) shortcut, and starts RigPlay.
3. On the first start, tick the apps you want (only **Music** is ticked by default; AC Rally and GT3 are optional) and press **Continue**. You can add or change apps later on the phone.
4. Scan the QR code in the RigPlay window with the phone camera. That's it: the button box opens in the phone's browser.

No installer wanted? **RigPlay.exe** from the same release runs as is (allow it in the firewall prompt on first start). If the phone can't connect, check that Windows marks your Wi‑Fi as a *Private* network, or tick *Also allow on Public networks* in the installer.

Updating: just install the new version over the old one. Your layout, presets and backups in `%APPDATA%\RigPlay` are kept.

Settings, presets and backups live in `%APPDATA%\RigPlay` (**Open folder** in the window). To keep everything next to the exe instead (portable mode), put a `config.json` beside `RigPlay.exe`. Tick **Start with Windows** to have it ready whenever the PC is on.

## Quick start (from source)

1. **Get the code**: `git clone https://github.com/<you>/rigplay.git`, or download the ZIP from GitHub and unpack it.
2. **Install dependencies**: double-click `install.bat`. It installs the packages for the same Python that `start.bat` uses and then checks the music and volume features.
3. **Start the server**: double-click `start.bat`. Leave the window open. On first launch Windows asks about the firewall: allow **private networks**.
4. The window shows something like this:
   ```
   Open on your phone:  http://192.168.1.50:8765
   ```
   plus a QR code for it. Scan it with the phone camera.

## Use it in the browser

Open the address (`http://<pc-ip>:8765`) in Chrome on the phone, or scan the QR code. The **PC** dot in the dock turns green when connected.

- Hold the phone sideways. If it is upright or rotation is locked, the page turns itself sideways.
- Home screen → **Full Screen** hides the browser bars.
- To keep the screen on, enable Developer options → **Stay awake** while the phone is charging.

That's all you need to play. Installing it as an app (next section) is optional.

## Install it as an app (PWA)

Installed, it gets its own icon, opens full screen in landscape and has no browser bars. Chrome only installs apps from **https** addresses, so the server also runs on port `8443` with its own small certificate authority. You set this up once.

Easiest way on Android: Home screen → **Install App** walks you through the steps below with buttons. On iPhone, use Home screen → **Add to Home** instead.

1. **Install the certificate on the phone**
   - Open `http://<pc-ip>:8765/ca.crt` in Chrome. This downloads `RigPlay-CA.crt`.
   - Settings → Security (and privacy) → Encryption & credentials → **Install a certificate** → **CA certificate** → confirm the warning → pick `RigPlay-CA.crt`.
     (The menu path differs a little between phone makers; search the settings for "certificate".)
2. **Install the app**
   - Open `https://<pc-ip>:8443` in Chrome. It should load without a certificate warning.
   - Menu ⋮ → **Install app**.
3. **Find it**: it appears in the app list as **RigPlay**. If it isn't on the home screen, drag it there from the app list. On Xiaomi, Huawei and Honor phones, allow Chrome to create home screen shortcuts (Settings → Apps → Chrome → Permissions) and install again. `chrome://webapks` lists the installed web apps.

> **Tip:** the installed app is tied to the PC's IP address. Give the PC a fixed address in your router (DHCP reservation) so the app keeps working.

## iPhone

On an iPhone the app runs as a Home Screen web app from Safari. No certificate is needed for that.

1. Open `http://<pc-ip>:8765` in **Safari** (scan the QR code with the Camera app). Other browsers on iOS can't add web apps that open full screen.
2. Tap **Share** (on iOS 26 it's under **⋯**) → **Add to Home Screen**, keep **Open as Web App** on, tap **Add**. The Home screen tile **Add to Home** in RigPlay shows the same steps.
3. Open **RigPlay** from the Home Screen. It opens without Safari bars; hold the phone sideways (or keep it upright with rotation lock on, the page turns itself).

What's different from Android:

- **Screen lock**: over `http` iOS doesn't let the page keep the screen on. Set Settings → Display & Brightness → **Auto-Lock → Never** while you race, or use the https address below (iOS 18.4+ keeps the screen on there).
- **No vibration**: Safari has no vibration API, so taps have no haptic feedback.
- **No Full Screen tile**: iPhone Safari can't go full screen from a page; the Home Screen web app is the full-screen mode.

**Optional, https on iPhone** (keeps the screen on, opens offline with "Connecting to PC…"):

1. Open `http://<pc-ip>:8765/ca.crt` in **Safari** → **Allow** the configuration profile download.
2. Settings → **Profile Downloaded** (top of Settings) → **Install** → enter the passcode → **Install**.
3. Settings → General → About → **Certificate Trust Settings** → turn on **RigPlay local CA**. Without this step Safari still shows a warning.
4. Open `https://<pc-ip>:8443` in Safari and add it to the Home Screen as above. Remove the old `http` icon if you added one.

To remove the certificate later: Settings → General → VPN & Device Management → *RigPlay local CA* → Remove Profile.

**About the certificate:** the certificate authority is created on your PC (`certs/`) on first start. It is limited by name constraints to private network addresses (`192.168.x.x`, `10.x.x.x`, `172.16–31.x.x`, `127.0.0.1`), so it can't be used to impersonate any website on the internet. Still, **never share or commit `certs/ca.key`** (it is in `.gitignore`). To remove trust later, go to Settings → Trusted credentials → User and delete *RigPlay local CA* (older setups may show an earlier name).

## Optional: Android app

`android/` contains a tiny wrapper app: a full-screen landscape WebView that keeps the screen on, ignores the Back button mid-stage and asks for the PC address on first launch. Use it if you don't want to install the certificate.

1. Open the `android` folder in Android Studio and wait for the Gradle sync.
2. Connect the phone with USB debugging on and press **Run ▶**, or use **Build → Build APK(s)** and copy `app/build/outputs/apk/debug/app-debug.apk` to the phone.
3. Enter the address from the server window, e.g. `192.168.1.50:8765`. To change it later: Home screen → **PC Address**.

The app only shows the page served by your PC, so UI updates never need a rebuild.

## Bind the controls in the game

Every tile sends a key (see `config.json`). Bind them like any keyboard key:

1. Open the game's controls settings and pick an action, e.g. *Ignition*.
2. Tap the matching tile on the phone. The game records the key.

The AC Rally app uses numpad keys for game functions (Ignition `Num7`, Starter `Num8`, Lights `Num4`, Wipers `Num5`, Recover `Num9`). These are rarely bound by default; change them in `config.json` if one clashes. **Go / Enter**, the **Keyboard** page, music and volume work without any binding.

**Restart** is a macro for the AC Rally pause menu: `Esc` → 6 × `Down` (to *RESTART*) → `Enter` → `Up` (to *CONFIRM*) → `Enter`. If a game update changes the menu, adjust the macro (see below).

## Customize on the phone

Home screen → **Customize**. Icons start to jiggle, like on an iPhone:

- **Drag** an app to reorder it, tap **−** to delete it, tap **+** to add a blank app, a preset from the PC, or a preset file from the phone.
- **Tap an app** to edit its pages and tiles. Tap a tile to change its type, name, key, colour, icon and size; drag tiles to reorder; **Add Tile** at the end of the grid.
- Tap the current page tab to rename it, change the number of columns, move, duplicate or delete it. **+** adds a page. Tap the app name for its icon, colour and sharing options.
- The **Test** button next to a key sends it to the PC right away. Handy when the game's controls menu waits for you to press the key you want to bind.
- **Done** saves to `config.json` on the PC (the previous version goes to `backups/`). **Cancel** throws your changes away. The clock button shows the history; tap a version to restore it.

Shortcut: long-press the app name above the tabs to edit that app directly. To turn editing off (for example on a shared network), add `"editor": false` to `config.json`.

## Presets: share a layout for a game

A preset is one app (all its pages and tiles) in a small JSON file:

```json
{ "rigplay": "preset", "version": 1, "game": "Assetto Corsa Rally", "author": "you", "app": { "name": "AC Rally", "pages": [ ... ] } }
```

- **Export**: Customize → tap an app → tap its name → **Save as Preset on PC** (writes `presets/<name>.json`) or **Download Preset File**.
- **Import**: Customize → **+** → pick one from *Presets on the PC* or **Import Preset File…**. A bare app or a whole `config.json` works too.
- **Share**: send the file to a friend, or open a pull request that adds it to [`presets/`](presets/) so everyone gets it.

Ready-made: [AC Rally](presets/ac-rally.json), [GT3](presets/gt3.json), [Music](presets/music.json).

## Configuration

Everything lives in `config.json`. The editor on the phone writes it for you, but you can also edit it by hand: the layout reloads as soon as you save, and a broken file is ignored (the old layout keeps working and the log says what's wrong).

```json
{
  "port": 8765,
  "https_port": 8443,
  "backend": "keyboard",
  "haptics": true,
  "apps": [
    {
      "name": "AC Rally",
      "icon": "rally",
      "pages": [
        {
          "name": "Stage",
          "cols": 4,
          "controls": [
            { "type": "toggle", "label": "Ignition", "key": "num7", "color": "red", "guard": true },
            { "type": "button", "label": "Starter", "style": "start", "key": "num8", "rows": 2 },
            { "type": "button", "label": "Restart", "color": "amber", "hold_ms": 30, "gap_ms": 30,
              "macro": ["esc", 500, "down", "down", "down", "down", "down", "down", 250, "enter", 500, "up", 150, "enter"] }
          ]
        }
      ]
    }
  ]
}
```

### Apps and pages

| Field | Where | Meaning |
|---|---|---|
| `apps` | root | List of apps. Each one is an icon in the dock and on the Home screen. |
| `name`, `icon`, `color` | app | Title, icon (`rally`, `car`, `music`, or any icon name below) and colour of the app icon. |
| `pages` | app | Tabs shown at the top of the app. |
| `name`, `cols` | page | Tab title and number of tile columns. |
| `controls` | page | Tiles, laid out left to right, top to bottom. |

### Control types

| `type` | Behaviour | Fields |
|---|---|---|
| `button` | Held while your finger is down. With `style: "start"` it becomes the big red ENGINE START tile. With `macro` it runs a key sequence. | `key` (or `btn`), `style`, `macro`, `hold_ms`, `gap_ms` |
| `toggle` | Short press; the tile fills with colour while it's "on". The state only reflects taps on the phone, not the game. | `key` (or `btn`) |
| `encoder` | Big − and + buttons. `repeat: true` repeats while held. | `key_minus`, `key_plus` (or `btn_minus`, `btn_plus`), `repeat` |
| `volume` | Volume slider with − / +. `target: "master"` is the PC volume; `apps` is a list of process names or parts of names (`"chrome.exe"`, `"rally"`). | `target`, `apps`, `step` |
| `nowplaying` | Now playing card: cover, title, progress and seeking, play / pause / skip. | `span`, `rows` |

Fields for every tile: `label`, `color`, `icon`, `guard: true` (first tap arms, second tap within 3 s fires), `span` (columns), `rows` (rows).

**Colours:** `red`, `blue`, `cyan`, `green`, `amber`, `yellow`, `white`, `graphite`, `purple`, `pink`, `teal`.

**Icons** (picked from the label when omitted): `key`, `power`, `flag`, `headlight`, `wiper`, `recover`, `restart`, `gauge`, `bolt`, `hazard`, `turnL`, `turnR`, `up`, `down`, `left`, `right`, `camera`, `mic`, `xmark`, `enter`, `speaker`, `mute`, `dial`, `vr`, `chat`, `mirror`, `record`, `wrench`, `gamepad`, `video`, `car`, `music`.

### Key names

`a`–`z`, `0`–`9`, `f1`–`f24`, `num0`–`num9`, `enter`, `esc`, `space`, `tab`, `backspace`, `up`, `down`, `left`, `right`, `home`, `end`, `pageup`, `pagedown`, `insert`, `delete`, `shift`, `ctrl`, `alt` (also `lshift`, `rctrl`, …), and `- = [ ] ; ' , . / \ `` ` ``. Combine keys with `+`, e.g. `shift+i`.

Media keys always go to Windows, whichever window is focused: `volume_up`, `volume_down`, `mute`, `play_pause`, `next_track`, `prev_track`, `stop`.

### Macros

`"macro": ["esc", 500, "down", "enter"]`: names are tapped in order, and numbers are pauses in milliseconds. `hold_ms` sets how long each key is held (default 60) and `gap_ms` the pause after each key (default 120). Make them smaller to go faster, larger if the game misses presses.

### Backends

- `keyboard` (default): every control presses its `key`. No drivers needed; the game window must be focused.
- `vjoy`: controls with a `btn` press buttons on a [vJoy](https://github.com/BrunnerInnovation/vJoy/releases) virtual joystick, which works even without focus. Controls with only a `key` still press keys. In *Configure vJoy* set enough buttons (e.g. 64).
- `dry`: only prints presses in the server window. Useful for testing.

## Server window and auto-reload

- Keep `start.bat` running. When a `.py` file changes, the server restarts itself (exit code 3 tells `start.bat` to loop). When `config.json` changes, the layout reloads without a restart. When `index.html` or `editor.js` changes, connected phones reload the page.
- Home screen → **Restart PC** restarts the server from the phone (tap twice).
- Before a restart the server releases every held button, so nothing stays pressed in the game.

## Troubleshooting

| Problem | What to do |
|---|---|
| Phone can't open the page | Phone and PC must be on the same network (not a guest Wi‑Fi). Allow RigPlay (or Python) in the Windows firewall for private networks, and make sure the Wi‑Fi is set to *Private* in Windows. |
| RigPlay.exe says the port is busy | Another RigPlay (or `start.bat`) is already running. Close it first. |
| Windows Defender / SmartScreen warns about RigPlay.exe | The exe isn't code-signed. Build it yourself with `build.bat` if you prefer. |
| Tiles don't do anything in the game | Bind the key in the game first. Make sure the game window is focused (keyboard backend). |
| "No media info" on the music card | Run `install.bat`; it ends by running `python media.py`, which lists the players Windows sees. |
| Volume tile says "Not playing right now" | That app has no sound at the moment. Run `python mixer.py` while it plays to see its process name, and put it in `apps`. |
| "Run install.bat on the PC" on volume tiles | The `pycaw` package is missing for the Python that `start.bat` uses. |
| `https://…:8443` shows a certificate warning | The CA certificate isn't installed on the phone, or the PC's IP is not a private address. On iPhone, also turn it on in Certificate Trust Settings. |
| iPhone: the app shows Safari bars | It was opened in Safari, not from the Home Screen, or was added from Chrome. Add it again from Safari with **Open as Web App** on. |
| iPhone: "Connecting to PC…" after switching apps | It reconnects by itself within a second or two. If it stays, check that the PC still runs `start.bat`. |
| Install app does nothing / app not visible | See *Find it* above; check `chrome://webapks`. |
| A macro stops on the wrong menu item | Increase `gap_ms` or the pauses in the macro. |

Errors from the music and volume features also appear in the server window, on lines starting with `!`.

## Project structure

```
server.py          web server, WebSocket, routing presses, auto-reload
desktop.py         the desktop app (RigPlay.exe): server + window with a QR code
layout.py          layout editor API: validation, saving with backups, presets
editor.js          the layout editor on the phone
keys.py            Windows key sender (SendInput scan codes, media keys)
media.py           "now playing" from Windows media sessions (winrt)
mixer.py           master and per-app volume (pycaw)
tls.py             local certificate authority + https certificate for the PWA
index.html         the whole phone UI (single file, no build step)
config.json        apps, pages and controls
presets/           ready-made layouts for games (one app per file)
pwa/               web app manifest, service worker, icons
android/           optional Android wrapper app (Android Studio project)
docs/screenshots/  images for this README
install.bat        installs dependencies and checks the setup
start.bat          runs the server and restarts it on request
build.bat          builds dist\RigPlay.exe with PyInstaller
installer/         Inno Setup script for RigPlay-Setup.exe
.github/workflows/ builds RigPlay.exe on every pull request and publishes it on version tags
```

## Releases

Push a version tag and GitHub Actions builds `RigPlay.exe`, runs a self-test, builds `RigPlay-Setup.exe` and attaches both to a new release:

```powershell
git tag v1.0.0
git push origin v1.0.0
```

Run `python media.py` or `python mixer.py` on their own for diagnostics.

## Support

RigPlay is free. If it makes your rig better, you can [buy me a coffee on Ko-fi](https://ko-fi.com/yehorkotelevets) ☕

## Notes

- CarPlay is a trademark of Apple Inc. RigPlay is an independent hobby project, not affiliated with or endorsed by Apple, Kunos Simulazioni or any game publisher. Game names are used only to label the preset layouts.
