"""
RigPlay server.

The phone opens a page in its browser and sends presses over a WebSocket;
the server turns them into virtual joystick buttons (vJoy) or key presses.

Run:  python server.py            (uses config.json next to it)
      python server.py my.json    (another config)
      python desktop.py           (same server in a window with a QR code; this is RigPlay.exe)
"""
import asyncio
import hashlib
import os
import json
import socket
import sys
from pathlib import Path
from types import SimpleNamespace

from aiohttp import web, WSMsgType

FROZEN = getattr(sys, "frozen", False)          # running as RigPlay.exe (PyInstaller)
HERE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))   # page, icons, defaults


def data_dir():
    """Where config.json, presets, backups and certificates live (must be writable).

    Source checkout: next to server.py. RigPlay.exe: next to the exe if a config.json is
    already there (portable), otherwise %APPDATA%\\RigPlay.
    """
    if not FROZEN:
        return HERE
    exe_dir = Path(sys.executable).resolve().parent
    if (exe_dir / "config.json").exists():
        return exe_dir
    return Path(os.environ.get("APPDATA", Path.home())) / "RigPlay"


DATA = data_dir()
CONFIG_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].endswith(".json") else DATA / "config.json"


HTTPS_PORT = None    # set by build() when HTTPS (the installable app) is on; sent to the phone
FIRST_RUN = False   # True when this start created config.json (the window then asks which apps to set up)
STARTER_APP = "Music"


def first_run():
    """RigPlay.exe on a new PC: copy the default config and presets out of the exe.

    The new config starts with only the Music app; the desktop window lets the user tick
    which game presets to add (see starter_apps / set_apps).
    """
    global FIRST_RUN
    import shutil
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    # every start: presets that are new in this version are added; existing files (maybe
    # edited by the user) are never overwritten, so updates keep the user's presets
    presets = layout.preset_dir(CONFIG_PATH)
    bundled = HERE / "presets"
    if bundled.is_dir() and bundled.resolve() != presets.resolve():
        presets.mkdir(exist_ok=True)
        for f in bundled.glob("*.json"):
            if not (presets / f.name).exists():
                shutil.copyfile(f, presets / f.name)
    if CONFIG_PATH.exists():   # the user's layout is never replaced
        return
    cfg = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
    music = [a for a in cfg.get("apps", []) if a.get("name") == STARTER_APP]
    if music:
        cfg["apps"] = music
    layout.write(CONFIG_PATH, cfg)
    FIRST_RUN = True


def starter_apps():
    """Presets the user can pick on first run: [(file, name, game)], Music first."""
    items = [(p["file"], p["name"], p.get("game")) for p in layout.presets(CONFIG_PATH)]
    return sorted(items, key=lambda p: (p[1] != STARTER_APP, p[1].lower()))


def set_apps(files):
    """Replace the apps in config.json with the given preset files (in that order)."""
    apps = []
    for f in files:
        data = json.loads((layout.preset_dir(CONFIG_PATH) / f).read_text(encoding="utf-8"))
        apps += layout.read_preset(data)
    return layout.save(CONFIG_PATH, apps)


# ---------------------------------------------------------------- output

import keys  # noqa: E402
import layout  # noqa: E402
import media  # noqa: E402
import mixer  # noqa: E402
import tls  # noqa: E402


class Output:
    """Routes each press to the right place.

    - media keys (volume_up, play_pause, ...) always go to Windows, whatever the backend,
      so they work on top of any game;
    - backend "vjoy": controls with a `btn` press a vJoy button, controls with only a `key`
      press that key (menu keys like Enter must be real keys);
    - backend "keyboard": every control presses its `key`;
    - backend "dry": only logs.
    """
    def __init__(self, cfg):
        self.kind = cfg.get("backend", "keyboard")
        self.vjoy = None
        if self.kind == "vjoy":
            import pyvjoy  # imported here so keyboard/dry work without vJoy
            self.vjoy = pyvjoy.VJoyDevice(cfg.get("vjoy_device", 1))
            self.vjoy.reset()

    @staticmethod
    def _field(ctl, name, which):
        return ctl.get(f"{name}_{which}" if which else name)

    def check(self, ctl):
        if ctl["type"] in ("nowplaying", "volume"):
            return
        if ctl.get("macro"):
            for step in ctl["macro"]:
                if not isinstance(step, (int, float)):
                    keys.parse(step)
            return
        for which in ((None,) if ctl["type"] != "encoder" else ("minus", "plus")):
            k = self._field(ctl, "key", which)
            if k:
                keys.parse(k)
            elif self._field(ctl, "btn", which) is None:
                raise ValueError(f"{ctl.get('label')}: needs a key or btn")

    def _route(self, ctl, which):
        key, btn = self._field(ctl, "key", which), self._field(ctl, "btn", which)
        if key and keys.is_media(key):
            return "key", key
        if self.vjoy and btn is not None:
            return "btn", btn
        if key:
            return "key", key
        return "btn", btn

    def _do(self, ctl, which, pressed):
        how, code = self._route(ctl, which)
        name = f"{ctl.get('label', '?')}{' ' + which if which else ''}"
        if self.kind == "dry":
            print(f"  {'↓' if pressed else '↑'} {name}  [{how} {code}]", flush=True)
        elif how == "key":
            (keys.down if pressed else keys.up)(code)
        elif self.vjoy:
            self.vjoy.set_button(code, 1 if pressed else 0)
        else:
            print(f"  ! {name}: no key set, skipped")

    async def macro(self, ctl):
        """Run a key sequence: names are tapped, numbers are pauses in ms."""
        for step in ctl["macro"]:
            if isinstance(step, (int, float)):
                await asyncio.sleep(step / 1000)
                continue
            if self.kind == "dry":
                print(f"  » {ctl.get('label')}: {step}", flush=True)
            else:
                keys.down(step)
                await asyncio.sleep(ctl.get("hold_ms", 60) / 1000)   # some menus need a longer press
                keys.up(step)
            await asyncio.sleep(ctl.get("gap_ms", 120) / 1000)

    def press(self, ctl, which=None):
        self._do(ctl, which, True)

    def release(self, ctl, which=None):
        self._do(ctl, which, False)


# ---------------------------------------------------------------- state

class Box:
    def __init__(self, cfg):
        self.cfg = cfg
        self.backend = Output(cfg)
        self.pulse_ms = cfg.get("pulse_ms", 80)
        self.controls = {}          # id -> control dict
        if "apps" not in cfg:  # old single-game config: wrap it into one app
            cfg["apps"] = [{"name": cfg.get("title", "RigPlay"), "pages": cfg.pop("pages")}]
        for a, app in enumerate(cfg["apps"]):
            for p, page in enumerate(app["pages"]):
                for c, ctl in enumerate(page["controls"]):
                    ctl["id"] = f"{a}.{p}.{c}"
                    self.controls[ctl["id"]] = ctl
                    self.backend.check(ctl)
        self.toggles = {cid: False for cid, c in self.controls.items()
                        if c["type"] == "toggle"}
        self.clients = set()
        self.np = media.NowPlaying()
        self.has_np = any(c["type"] == "nowplaying" for c in self.controls.values())
        self.vols = {cid: c for cid, c in self.controls.items() if c["type"] == "volume"}
        self.levels = {}
        self.held = {}              # (cid, which) -> websocket holding it

    def client_config(self):
        return {"title": self.cfg.get("title", "RigPlay"),
                "haptics": self.cfg.get("haptics", True),
                "backend": self.backend.kind,
                "editor": self.cfg.get("editor", True),
                "https_port": HTTPS_PORT,
                "apps": self.cfg["apps"]}

    async def broadcast(self, msg):
        data = json.dumps(msg)
        for ws in list(self.clients):
            try:
                await ws.send_str(data)
            except ConnectionError:
                pass

    async def pulse(self, ctl, which=None):
        self.backend.press(ctl, which)
        await asyncio.sleep(self.pulse_ms / 1000)
        self.backend.release(ctl, which)

    async def handle(self, ws, msg):
        if msg.get("t") == "restart":
            print("\n* restart requested from the phone\n", flush=True)
            restart(self)
        if msg.get("t") == "media":
            asyncio.create_task(self.media_cmd(msg.get("cmd"), msg.get("pos")))
            return
        if msg.get("t") == "vol":
            await self.vol_cmd(msg)
            return
        if msg.get("t") == "test" and self.cfg.get("editor", True):
            asyncio.create_task(self.test_key(str(msg.get("key", ""))))
            return
        ctl = self.controls.get(msg.get("id"))
        if not ctl or ctl["type"] == "nowplaying":
            return
        which = msg.get("which")            # "minus"/"plus" for encoders
        t = msg.get("t")
        key = (ctl["id"], which)

        if ctl["type"] == "button" and ctl.get("macro"):
            if t == "down":
                asyncio.create_task(self.backend.macro(ctl))
            return

        if ctl["type"] == "button":
            if t == "down" and key not in self.held:
                self.held[key] = ws
                self.backend.press(ctl, which)
            elif t == "up" and key in self.held:
                del self.held[key]
                self.backend.release(ctl, which)

        elif ctl["type"] == "toggle" and t == "tap":
            self.toggles[ctl["id"]] = not self.toggles[ctl["id"]]
            asyncio.create_task(self.pulse(ctl))
            await self.broadcast({"t": "state", "toggles": self.toggles})

        elif ctl["type"] == "encoder" and t == "tap" and which in ("minus", "plus"):
            asyncio.create_task(self.pulse(ctl, which))

    async def test_key(self, combo):
        """Editor's Test button: tap a key, e.g. while the game waits for a binding."""
        try:
            keys.parse(combo)
        except ValueError:
            return
        print(f"  » test key: {combo}", flush=True)
        if self.backend.kind != "dry":
            keys.down(combo)
            await asyncio.sleep(0.08)
            keys.up(combo)

    async def media_loop(self):
        """Poll the active player and the mixer once a second while a phone is connected."""
        last = None
        while True:
            await asyncio.sleep(1)
            if not self.clients:
                continue
            if self.has_np:
                st = await self.np.poll()
                if st != last:
                    last = dict(st)
                    await self.broadcast({"t": "media", **st})
            if self.vols:
                await self.poll_levels()

    @staticmethod
    def vol_target(ctl):
        return "master" if ctl.get("target") == "master" else ctl.get("apps", [])

    async def poll_levels(self, force=False):
        new = {}
        for cid, ctl in self.vols.items():
            try:
                new[cid] = await mixer.get(self.vol_target(ctl))
            except Exception as e:
                print(f"  ! mixer: {type(e).__name__}: {e}", flush=True)
                new[cid] = None
        if force or new != self.levels:
            self.levels = new
            await self.broadcast({"t": "vol", "levels": new, "ok": mixer.AVAILABLE})

    async def vol_cmd(self, msg):
        ctl = self.vols.get(msg.get("id"))
        if not ctl:
            return
        target = self.vol_target(ctl)
        level, delta = msg.get("set"), msg.get("delta")
        if not mixer.AVAILABLE:
            # no pycaw: master volume still works through media keys
            if target == "master" and delta:
                k = "volume_up" if delta > 0 else "volume_down"
                keys.down(k)
                keys.up(k)
            return
        try:
            got = await mixer.set_level(target, level=level, delta=delta)
        except Exception as e:
            print(f"  ! mixer: {type(e).__name__}: {e}", flush=True)
            got = None
        self.levels[ctl["id"]] = got
        await self.broadcast({"t": "vol", "levels": {ctl["id"]: got}, "ok": True})

    async def media_cmd(self, cmd, pos=None):
        if cmd in ("prev", "toggle", "next", "seek"):
            await self.np.command(cmd, pos)
            await asyncio.sleep(0.25)
            await self.broadcast({"t": "media", **(await self.np.poll())})

    def release_all_from(self, ws):
        """Phone dropped off: release everything it was holding."""
        for key, owner in list(self.held.items()):
            if owner is ws:
                del self.held[key]
                self.backend.release(self.controls[key[0]], key[1])


# ---------------------------------------------------------------- web

# ---------------------------------------------------------------- auto-reload

RESTART_CODE = 3  # start.bat restarts the server when it exits with this code


def restart(box):
    for ctl_id, which in list(box.held):  # never leave a button held down
        box.backend.release(box.controls[ctl_id], which)
    if FROZEN:  # no start.bat around the exe: start a fresh copy of ourselves
        import subprocess
        subprocess.Popen([sys.executable, *sys.argv[1:]], close_fds=True)
        os._exit(0)
    os._exit(RESTART_CODE)


def watched():
    files = [] if FROZEN else list(HERE.glob("*.py"))
    return {f: f.stat().st_mtime for f in files if f.exists()}


def config_mtime():
    try:
        return CONFIG_PATH.stat().st_mtime
    except OSError:
        return None


async def reload_config(app):
    """config.json changed (layout editor or by hand): rebuild without restarting the process.

    A broken file keeps the old layout running and prints why."""
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        new = Box(cfg)
    except Exception as e:
        print(f"\n! config.json has a problem, keeping the old layout: {type(e).__name__}: {e}\n", flush=True)
        return
    old = app["live"].box
    for ctl_id, which in list(old.held):
        old.backend.release(old.controls[ctl_id], which)
    old.held.clear()
    app["live"].box = new
    app["live"].media.cancel()
    app["live"].media = asyncio.create_task(new.media_loop())
    print("* config.json changed, layout reloaded", flush=True)
    for ws in list(old.clients):   # phones reconnect at once and get the new layout
        await ws.close()


PAGE_FILES = ("index.html", "editor.js")


def page_version():
    h = hashlib.md5()
    for name in PAGE_FILES:
        if (HERE / name).exists():
            h.update((HERE / name).read_bytes())
    return h.hexdigest()[:10]


async def watch_loop(app):
    """Code/config changed -> restart the server; page changed -> reload the phones."""
    code, page, conf = watched(), page_version(), config_mtime()
    while True:
        await asyncio.sleep(1)
        try:
            now, new_page, new_conf = watched(), page_version(), config_mtime()
        except OSError:  # file is being written right now
            continue
        if now != code:
            print("\n* files changed, restarting the server...\n", flush=True)
            await asyncio.sleep(0.5)  # let the editor finish writing
            restart(app["live"].box)
        if new_conf != conf:
            conf = new_conf
            await asyncio.sleep(0.3)
            await reload_config(app)
        if new_page != page:
            page = new_page
            print("* page changed, reloading the phones", flush=True)
            await app["live"].box.broadcast({"t": "reload"})


async def index(request):
    return web.FileResponse(HERE / "index.html", headers={"Cache-Control": "no-store"})


async def editor_js(request):
    return web.FileResponse(HERE / "editor.js", headers={"Content-Type": "text/javascript", "Cache-Control": "no-store"})


async def art(request):
    data = request.app["live"].box.np.art
    if not data:
        raise web.HTTPNotFound()
    ctype = "image/png" if data[:4] == b"\x89PNG" else "image/jpeg"
    return web.Response(body=data, content_type=ctype, headers={"Cache-Control": "max-age=3600"})


async def ws_handler(request):
    box: Box = request.app["live"].box
    ws = web.WebSocketResponse(heartbeat=5)
    await ws.prepare(request)
    box.clients.add(ws)
    peer = request.remote
    print(f"+ connected {peer}")
    await ws.send_str(json.dumps({"t": "init", "config": box.client_config(),
                                  "toggles": box.toggles, "version": page_version()}))
    if box.has_np:
        await ws.send_str(json.dumps({"t": "media", **(await box.np.poll())}))
    if box.vols:
        await box.poll_levels(force=True)
    try:
        async for m in ws:
            if m.type == WSMsgType.TEXT:
                try:
                    await box.handle(ws, json.loads(m.data))
                except (ValueError, KeyError) as e:
                    print(f"  ! bad message: {e}")
    finally:
        box.release_all_from(ws)
        box.clients.discard(ws)
        print(f"- disconnected {peer}")
    return ws


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def show_address(url):
    print("\n  Open on your phone:  " + url + "\n")
    try:
        import qrcode
        qr = qrcode.QRCode(border=1)
        qr.add_data(url)
        qr.print_ascii(invert=True)
    except ImportError:
        pass


def build():
    """Create the web app. Returns (app, info) where info has the addresses to show."""
    first_run()
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    app = web.Application()
    app["live"] = SimpleNamespace(box=Box(cfg), media=None)  # swapped when config.json changes
    app.router.add_get("/", index)
    app.router.add_get("/ws", ws_handler)
    app.router.add_get("/editor.js", editor_js)
    layout.setup(app, CONFIG_PATH, cfg.get("editor", True))
    if (HERE / "assets").is_dir():
        app.router.add_static("/assets", HERE / "assets")
    app.router.add_get("/art", art)
    # PWA files (manifest, service worker, icons) are served from the site root
    pwa = HERE / "pwa"
    types = {".webmanifest": "application/manifest+json", ".js": "text/javascript", ".png": "image/png"}
    for f in pwa.glob("*"):
        async def serve(request, f=f):
            return web.FileResponse(f, headers={"Content-Type": types.get(f.suffix, "application/octet-stream"),
                                                "Cache-Control": "no-cache"})
        app.router.add_get("/" + f.name, serve)

    async def start_bg(app):
        app["live"].media = asyncio.create_task(app["live"].box.media_loop())
        app["watch_task"] = asyncio.create_task(watch_loop(app))
    app.on_startup.append(start_bg)
    if app["live"].box.has_np:
        print("Now playing:", "ok" if media.AVAILABLE else
              f"OFF ({media.IMPORT_ERROR}) -> run install.bat")
    if app["live"].box.vols:
        print("Volume mixer:", "ok" if mixer.AVAILABLE else
              f"OFF ({mixer.error() or 'Windows only'}) -> run install.bat")
    port = cfg.get("port", 8765)
    https_port = cfg.get("https_port", 8443)
    certs = DATA / "certs"

    async def ca_cert(request):
        return web.FileResponse(tls.ca_path(certs), headers={
            "Content-Type": "application/x-x509-ca-cert",
            "Content-Disposition": 'attachment; filename="RigPlay-CA.crt"'})
    app.router.add_get("/ca.crt", ca_cert)

    ctx = None
    if tls.AVAILABLE:
        try:
            ctx = tls.ssl_context(certs, [lan_ip()])
        except Exception as e:
            print(f"  ! https: {type(e).__name__}: {e}")
    else:
        print(f"HTTPS (installable app): OFF ({tls.IMPORT_ERROR}) -> run install.bat")

    global HTTPS_PORT
    HTTPS_PORT = https_port if ctx else None
    print(f"Backend: {cfg.get('backend', 'keyboard')}")
    print(f"Config:  {CONFIG_PATH}")
    ip = lan_ip()
    info = {"ip": ip, "port": port, "https_port": https_port, "tls": ctx,
            "url": f"http://{ip}:{port}", "https_url": f"https://{ip}:{https_port}" if ctx else None,
            "ca_url": f"http://{ip}:{port}/ca.crt" if ctx else None}
    return app, info


async def serve(app, info, started=None):
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", info["port"]).start()
    if info["tls"]:
        await web.TCPSite(runner, "0.0.0.0", info["https_port"], ssl_context=info["tls"]).start()
    if started:
        started()
    await asyncio.Event().wait()


def main():
    app, info = build()
    show_address(info["url"])
    if info["https_url"]:
        print("  Want it as an app? On the phone: Home screen -> Install App.\n")
    asyncio.run(serve(app, info))


if __name__ == "__main__":
    main()
