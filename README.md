<p align="center">
  <img src="pwa/icon-192.png" width="110" alt="RigPlay icon">
</p>

<h1 align="center">RigPlay</h1>

<p align="center">
  <b>Turn your phone into a CarPlay-style button box for sim racing.</b><br>
  Tap a tile and the game gets a key press. Music and volume are on the same screen.
</p>

<p align="center">
  <a href="https://github.com/Tornik73/rigplay/releases/latest"><img src="https://img.shields.io/github/v/release/Tornik73/rigplay?label=Download&logo=windows&color=0a84ff" alt="Download"></a>
  <a href="https://www.youtube.com/watch?v=tLkfC8PUYPk"><img src="https://img.shields.io/badge/Watch-demo-FF0000?logo=youtube&logoColor=white" alt="Watch demo"></a>
  <img src="https://img.shields.io/badge/PC-Windows%2010%20%7C%2011-555?logo=windows" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/phone-Android%20%7C%20iPhone-555?logo=android" alt="Android and iPhone">
  <a href="https://ko-fi.com/yehorkotelevets"><img src="https://img.shields.io/badge/Support-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white" alt="Support on Ko-fi"></a>
</p>

<p align="center">
  <a href="https://github.com/Tornik73/rigplay/releases/latest"><b>Download</b></a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#customize-on-the-phone">Customize</a> ·
  <a href="#presets">Presets</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="#support">Support</a>
</p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=tLkfC8PUYPk"><img src="docs/demo.gif" width="720" alt="RigPlay demo video"></a><br>
  <sub>▶ <a href="https://www.youtube.com/watch?v=tLkfC8PUYPk">Watch the demo with sound on YouTube (30 s)</a></sub>
</p>

<table>
  <tr>
    <td width="33%"><img src="docs/screenshots/home.png" alt="Home screen"><p align="center"><b>CarPlay-style home</b></p></td>
    <td width="33%"><img src="docs/screenshots/stage.png" alt="AC Rally button page"><p align="center"><b>Big touch tiles</b></p></td>
    <td width="33%"><img src="docs/screenshots/music.png" alt="Now playing"><p align="center"><b>Now playing</b></p></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/sound.png" alt="Per-app volume"><p align="center"><b>Per-app volume</b></p></td>
    <td><img src="docs/screenshots/editor-home.png" alt="Layout editor"><p align="center"><b>Edit on the phone</b></p></td>
    <td><img src="docs/screenshots/install.png" alt="Install as an app"><p align="center"><b>Install as an app</b></p></td>
  </tr>
</table>

## Features

| | |
|---|---|
| 🖥️ **One-file desktop app**<br>Run `RigPlay.exe`, scan the QR code, done. No Python, no setup. | 📱 **CarPlay-style interface**<br>A dock with recent apps, a Home screen, smooth landscape UI. |
| ✏️ **Layout editor on the phone**<br>Add, move and resize tiles, pages and apps. Every save is backed up. | 🏁 **Game presets**<br>AC Rally and GT3 included. Share yours as one small JSON file. |
| 🎵 **Now playing + volume mixer**<br>Cover art and controls for Spotify, YouTube and more; separate volume for PC, game and browser. | ⌨️ **Real key presses**<br>Scan codes that work in any game and any input language. Macros, guarded toggles, vJoy optional. |
| 🤖 **Android and iPhone**<br>Works in the browser, no app store needed. | 📲 **Installable app**<br>Full screen, own icon. **Home → Install App** walks you through it. |

## Quick start

<img src="docs/screenshots/pc-window.png" width="210" align="right" alt="RigPlay window on the PC">

1. Download **[RigPlay-Setup.exe](https://github.com/Tornik73/rigplay/releases/latest)** and run it.
   Windows may warn that the app isn't signed: **More info → Run anyway**.
2. On the first start, tick the apps you want (only **Music** by default) → **Continue**.
3. Scan the QR code with the phone camera. That's it.

Phone and PC must be on the same Wi‑Fi. Hold the phone sideways.

**Updating:** install the new version over the old one. Your layout, presets and backups in `%APPDATA%\RigPlay` are kept.

<details>
<summary>More: portable exe, firewall, where settings live, start with Windows</summary>

- The installer adds a Windows Firewall rule, a Start menu (and desktop) shortcut, and starts RigPlay.
- No installer wanted? **RigPlay.exe** from the same release runs as is (allow it in the firewall prompt on first start).
- If the phone can't connect, check that Windows marks your Wi‑Fi as a *Private* network, or tick *Also allow on Public networks* in the installer.
- Settings, presets and backups live in `%APPDATA%\RigPlay` (**Open folder** in the window). For a portable setup, put a `config.json` next to `RigPlay.exe`.
- Tick **Start with Windows** to have it ready whenever the PC is on.
- Requirements: Windows 10 or 11; an Android phone with Chrome or an iPhone with Safari (iOS 16.4+).

</details>

<details>
<summary>Run from source (Python)</summary>

1. Install Python 3.10+ from [python.org](https://www.python.org/downloads/) and tick **Add python.exe to PATH**.
2. `git clone https://github.com/Tornik73/rigplay.git`, or download the ZIP and unpack it.
3. Double-click `install.bat`: it installs the packages and checks the music and volume features.
4. Double-click `start.bat` and leave the window open. It shows the address and a QR code:
   ```
   Open on your phone:  http://192.168.1.50:8765
   ```

The server restarts itself when a `.py` file changes, reloads the layout when `config.json` changes, and reloads connected phones when `index.html` or `editor.js` changes. Home → **Restart PC** restarts it from the phone (tap twice). Held buttons are always released first.

</details>

## On the phone

- The **PC** dot in the dock turns green when connected.
- Home → **Full Screen** hides the browser bars (Android).
- To keep the screen on, enable Developer options → **Stay awake** while charging.

### Install it as an app

Installed, RigPlay gets its own icon and opens full screen without browser bars.

- **Android:** Home → **Install App** and follow the three steps.
- **iPhone:** open the address in **Safari** → Share → **Add to Home Screen** (Home → **Add to Home** shows how).

<details>
<summary>Android: manual steps and the certificate</summary>

Chrome only installs apps from **https** addresses, so the PC also serves RigPlay on port `8443` with its own small certificate authority. You set this up once.

1. **Install the certificate**: open `http://<pc-ip>:8765/ca.crt` in Chrome. If Android says it *can't install CA certificates* here, that's normal: the file is already saved to Downloads. Then Settings → Security → Encryption & credentials → **Install a certificate** → **CA certificate** → **Install anyway** → pick `RigPlay-CA.crt` from Downloads. (Search the settings for "certificate" if the path differs.)
2. **Install the app**: open `https://<pc-ip>:8443` in Chrome → menu ⋮ → **Install app**.
3. **Find it** in the app list as **RigPlay**. On Xiaomi, Huawei and Honor phones, allow Chrome to create home screen shortcuts (Settings → Apps → Chrome → Permissions) and install again. `chrome://webapks` lists installed web apps.

> **Tip:** the installed app is tied to the PC's IP address. Give the PC a fixed address in your router (DHCP reservation).

**About the certificate:** it is created on your PC (`certs/`) on first start and limited by name constraints to private network addresses (`192.168.x.x`, `10.x.x.x`, `172.16–31.x.x`, `127.0.0.1`), so it can't impersonate any website on the internet. Never share `certs/ca.key`. To remove it: Settings → Trusted credentials → User → *RigPlay local CA*.

</details>

<details>
<summary>iPhone details</summary>

1. Open `http://<pc-ip>:8765` in **Safari** (scan the QR code with the Camera app).
2. **Share** (on iOS 26 under **⋯**) → **Add to Home Screen**, keep **Open as Web App** on → **Add**.
3. Open **RigPlay** from the Home Screen and hold the phone sideways.

Differences from Android: over `http` iOS can't keep the screen on (set **Auto-Lock → Never** while racing), Safari has no vibration, and the Home Screen web app is the full-screen mode.

**Optional https on iPhone** (keeps the screen on):
1. Open `http://<pc-ip>:8765/ca.crt` in Safari → **Allow**.
2. Settings → **Profile Downloaded** → **Install**.
3. Settings → General → About → **Certificate Trust Settings** → turn on **RigPlay local CA**.
4. Open `https://<pc-ip>:8443` in Safari and add it to the Home Screen.

To remove it: Settings → General → VPN & Device Management → *RigPlay local CA* → Remove Profile.

</details>

<details>
<summary>Optional: Android wrapper app</summary>

`android/` contains a tiny full-screen landscape WebView app that keeps the screen on, ignores the Back button mid-stage and asks for the PC address on first launch. Use it if you don't want to install the certificate.

1. Open the `android` folder in Android Studio and wait for the Gradle sync.
2. Press **Run ▶** with the phone connected, or **Build → Build APK(s)** and copy `app/build/outputs/apk/debug/app-debug.apk` to the phone.
3. Enter the address from the PC window, e.g. `192.168.1.50:8765`. To change it later: Home → **PC Address**.

</details>

## Bind the controls in the game

1. In the game's controls settings, pick an action (e.g. *Lights*).
2. Tap the matching tile on the phone. The game records the key.

AC Rally uses numpad keys (Lights `Num4`, Wipers `Num5`, Recover `Num9`), which games rarely use by default. **Go / Enter**, the **Keyboard** page, music and volume work without any binding. **Restart** is a macro that opens the pause menu and confirms *Restart*.

## Customize on the phone

<table>
  <tr>
    <td width="33%"><img src="docs/screenshots/editor-home.png" alt="Edit apps"><p align="center"><b>Reorder and add apps</b></p></td>
    <td width="33%"><img src="docs/screenshots/editor-tile.png" alt="Edit a tile"><p align="center"><b>Edit any tile</b></p></td>
    <td width="33%"><img src="docs/screenshots/editor-add.png" alt="Add an app from a preset"><p align="center"><b>Add from presets</b></p></td>
  </tr>
</table>

Home → **Customize**. Icons jiggle like on an iPhone. Tap an app to edit its pages and tiles, **Done** saves, **Cancel** throws changes away.

<details>
<summary>All editor features</summary>

- **Drag** an app to reorder it, **−** deletes it, **+** adds a blank app, a preset from the PC, or a preset file from the phone.
- **Tap a tile** to change its type, name, key, colour, icon and size; drag tiles to reorder; **Add Tile** at the end of the grid.
- Tap the current page tab to rename it, change the number of columns, move, duplicate or delete it. **+** adds a page. Tap the app name for its icon, colour and sharing.
- **Test** next to a key sends it to the PC at once: handy while the game waits for you to press a key to bind.
- **Done** saves `config.json` on the PC (the old version goes to `backups/`). The clock button shows the history; tap a version to restore it.
- Shortcut: long-press the app name above the tabs to edit that app. To turn editing off (e.g. on a shared network), add `"editor": false` to `config.json`.

</details>

## Presets

A preset is one app (all its pages and tiles) in a small JSON file. Ready-made: [AC Rally](presets/ac-rally.json), [GT3](presets/gt3.json), [Music](presets/music.json).

- **Export**: Customize → tap an app → tap its name → **Save as Preset on PC** or **Download Preset File**.
- **Import**: Customize → **+** → pick one from *Presets on the PC* or **Import Preset File…**.
- **Share**: send the file to a friend, or open a pull request that adds it to [`presets/`](presets/).

```json
{ "rigplay": "preset", "version": 1, "game": "Assetto Corsa Rally", "author": "you", "app": { "name": "AC Rally", "pages": [ ... ] } }
```

## Troubleshooting

| Problem | What to do |
|---|---|
| Phone can't open the page | Same network as the PC (not a guest Wi‑Fi). Allow RigPlay in the Windows firewall for private networks, and set the Wi‑Fi to *Private* in Windows. |
| "Port is busy" | Another RigPlay (or `start.bat`) is already running. Close it first. |
| SmartScreen warns about RigPlay.exe | The exe isn't code-signed. Build it yourself with `build.bat` if you prefer. |
| Tiles do nothing in the game | Bind the key in the game first, and keep the game window focused. |
| "No media info" on the music card | Run `install.bat`; it ends with `python media.py`, which lists the players Windows sees. |
| Volume tile says "Not playing right now" | That app has no sound right now. Run `python mixer.py` while it plays to see its process name, and put it in `apps`. |
| `https://…:8443` shows a certificate warning | The certificate isn't installed on the phone (on iPhone, also enable it in Certificate Trust Settings). |
| iPhone shows Safari bars | Open it from the Home Screen icon added in Safari with **Open as Web App** on. |
| A macro stops on the wrong menu item | Increase `gap_ms` or the pauses in the macro. |

Errors from the music and volume features appear in the log (**Log** in the window) on lines starting with `!`.

## For developers

<details>
<summary>How it works</summary>

```
 Phone (browser / installed app)  ──Wi‑Fi, WebSocket──▶  server.py on the PC  ──▶  key presses / vJoy  ──▶  game
                                  ◀── now playing, volume levels ───┘            └─▶  Windows media & volume mixer
```

</details>

<details>
<summary>Configuration reference (config.json)</summary>

The editor writes `config.json` for you, but you can edit it by hand: the layout reloads on save, and a broken file is ignored (the old layout keeps working and the log says what's wrong).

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

**Apps and pages**

| Field | Where | Meaning |
|---|---|---|
| `apps` | root | List of apps. Each one is an icon in the dock and on the Home screen. |
| `name`, `icon`, `color` | app | Title, icon (`rally`, `car`, `music`, or any icon name below) and colour of the app icon. |
| `pages` | app | Tabs shown at the top of the app. |
| `name`, `cols` | page | Tab title and number of tile columns. |
| `controls` | page | Tiles, laid out left to right, top to bottom. |

**Control types**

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

**Key names:** `a`–`z`, `0`–`9`, `f1`–`f24`, `num0`–`num9`, `enter`, `esc`, `space`, `tab`, `backspace`, `up`, `down`, `left`, `right`, `home`, `end`, `pageup`, `pagedown`, `insert`, `delete`, `shift`, `ctrl`, `alt` (also `lshift`, `rctrl`, …), and `- = [ ] ; ' , . / \ `` ` ``. Combine keys with `+`, e.g. `shift+i`. Media keys always go to Windows: `volume_up`, `volume_down`, `mute`, `play_pause`, `next_track`, `prev_track`, `stop`.

**Macros:** `"macro": ["esc", 500, "down", "enter"]`: names are tapped in order, numbers are pauses in milliseconds. `hold_ms` sets how long each key is held (default 60) and `gap_ms` the pause after each key (default 120).

**Backends**
- `keyboard` (default): every control presses its `key`. No drivers needed; the game window must be focused.
- `vjoy`: controls with a `btn` press buttons on a [vJoy](https://github.com/BrunnerInnovation/vJoy/releases) virtual joystick, which works without focus. Controls with only a `key` still press keys. In *Configure vJoy* set enough buttons (e.g. 64).
- `dry`: only prints presses. Useful for testing.

</details>

<details>
<summary>Project structure</summary>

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
docs/              screenshots and the demo preview for this README
install.bat        installs dependencies and checks the setup
start.bat          runs the server and restarts it on request
build.bat          builds dist\RigPlay.exe with PyInstaller
installer/         Inno Setup script for RigPlay-Setup.exe
.github/workflows/ builds RigPlay.exe on every pull request and publishes it on version tags
```

</details>

<details>
<summary>Releases</summary>

Push a version tag and GitHub Actions builds `RigPlay.exe`, runs a self-test, builds `RigPlay-Setup.exe` and attaches both to a new release:

```powershell
git tag v0.1.1
git push origin v0.1.1
```

Run `python media.py` or `python mixer.py` on their own for diagnostics.

</details>

## Support

RigPlay is free. If it makes your rig better, you can **[buy me a coffee on Ko-fi](https://ko-fi.com/yehorkotelevets)** ☕

<a href="https://ko-fi.com/yehorkotelevets"><img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Support RigPlay on Ko-fi"></a>

<sub>CarPlay is a trademark of Apple Inc. RigPlay is an independent hobby project, not affiliated with or endorsed by Apple, Kunos Simulazioni or any game publisher. Game names are used only to label the preset layouts.</sub>
