"""
Layout editing for RigPlay: the phone's editor saves apps/pages/tiles here.

- validate(apps)   checks and cleans a list of apps (unknown fields are dropped)
- save(path, apps) writes config.json atomically, after a timestamped backup
- presets          one app per JSON file in presets/, to share layouts for a game

HTTP API (registered by setup(app, ...)):
  POST /api/validate           {"apps": [...]}        -> {"ok", "apps", "errors"}
  PUT  /api/config             {"apps": [...]}        -> saves, the server then restarts
  GET  /api/keys                                      -> key names for the picker
  GET  /api/backups                                   -> saved versions, newest first
  POST /api/backups/restore    {"name": "..."}        -> puts a backup back
  GET  /api/presets                                   -> presets/*.json summary
  GET  /api/presets/{name}                            -> one preset
  POST /api/presets            {"app": {...}}         -> saves presets/<name>.json
"""
import json
import os
import re
import time
from pathlib import Path

from aiohttp import web

import keys

PRESET_VERSION = 1
MAX_BACKUPS = 30

COLORS = {"red", "blue", "cyan", "green", "amber", "yellow", "white", "graphite", "purple", "pink", "teal"}
TYPES = ("button", "toggle", "encoder", "volume", "nowplaying")
NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,24}$")


class Invalid(ValueError):
    pass


# ---------------------------------------------------------------- validation

def _text(v, what, max_len=40, required=True):
    if v is None or v == "":
        if required:
            raise Invalid(f"{what} is empty")
        return None
    if not isinstance(v, str):
        raise Invalid(f"{what} must be text")
    v = v.strip()
    if required and not v:
        raise Invalid(f"{what} is empty")
    if len(v) > max_len:
        raise Invalid(f"{what} is longer than {max_len} characters")
    return v


def _int(v, what, lo, hi):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v) or not lo <= v <= hi:
        raise Invalid(f"{what} must be a whole number from {lo} to {hi}")
    return int(v)


def _num(v, what, lo, hi):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi:
        raise Invalid(f"{what} must be a number from {lo} to {hi}")
    return v


def _key(v, what):
    v = _text(v, what, 40)
    try:
        keys.parse(v)
    except ValueError as e:
        raise Invalid(f"{what}: {e}") from None
    return v.lower().replace(" ", "")


def _common(c, out):
    if c.get("label") not in (None, ""):
        out["label"] = _text(c["label"], "Name")
    if c.get("icon"):
        if not isinstance(c["icon"], str) or not NAME_RE.match(c["icon"]):
            raise Invalid("Icon name is not valid")
        out["icon"] = c["icon"]
    if c.get("color"):
        if c["color"] not in COLORS:
            raise Invalid(f"Unknown color {c['color']!r}")
        out["color"] = c["color"]
    if c.get("span") is not None:
        span = _int(c["span"], "Width", 1, 6)
        if span != 1 or c.get("type") == "nowplaying":   # now playing is 2 wide by default
            out["span"] = span
    if c.get("rows") not in (None, 1):
        out["rows"] = _int(c["rows"], "Height", 1, 4)
    if c.get("guard"):
        out["guard"] = True


def control(c):
    if not isinstance(c, dict):
        raise Invalid("tile is not an object")
    t = c.get("type")
    if t not in TYPES:
        raise Invalid(f"unknown tile type {t!r}")
    out = {"type": t}
    _common(c, out)

    if t in ("button", "toggle"):
        if t == "button" and c.get("style") == "start":
            out["style"] = "start"
        if c.get("key"):
            out["key"] = _key(c["key"], "Key")
        if c.get("btn") is not None and c.get("btn") != "":
            out["btn"] = _int(c["btn"], "vJoy button", 1, 128)
        if t == "button" and c.get("macro"):
            steps = c["macro"]
            if not isinstance(steps, list) or len(steps) > 64:
                raise Invalid("Macro must be a list of up to 64 steps")
            out["macro"] = [_num(s, "Macro pause", 0, 10000) if isinstance(s, (int, float)) and not isinstance(s, bool)
                            else _key(s, "Macro step") for s in steps]
            if not any(isinstance(s, str) for s in out["macro"]):
                raise Invalid("Macro has no keys")
            out.pop("key", None)
            for f in ("hold_ms", "gap_ms"):
                if c.get(f) is not None:
                    out[f] = _int(c[f], f, 0, 2000)
        elif "key" not in out and "btn" not in out:
            raise Invalid("needs a key")

    elif t == "encoder":
        for side in ("minus", "plus"):
            if c.get(f"key_{side}"):
                out[f"key_{side}"] = _key(c[f"key_{side}"], f"Key {'−' if side == 'minus' else '+'}")
            if c.get(f"btn_{side}") not in (None, ""):
                out[f"btn_{side}"] = _int(c[f"btn_{side}"], "vJoy button", 1, 128)
            if f"key_{side}" not in out and f"btn_{side}" not in out:
                raise Invalid(f"needs a key for {'−' if side == 'minus' else '+'}")
        if c.get("repeat"):
            out["repeat"] = True

    elif t == "volume":
        out.pop("guard", None)
        if c.get("target") == "master":
            out["target"] = "master"
        else:
            apps = c.get("apps")
            if isinstance(apps, str):
                apps = [a for a in re.split(r"[,\s]+", apps) if a]
            if not isinstance(apps, list) or not apps or len(apps) > 20:
                raise Invalid("Volume needs 'PC' or at least one program name")
            out["apps"] = [_text(a, "Program name", 60) for a in apps]
        if c.get("step") is not None:
            out["step"] = _num(c["step"], "Step", 0.01, 0.5)
        if c.get("hint"):
            out["hint"] = _text(c["hint"], "Hint", 60)

    elif t == "nowplaying":
        out.pop("guard", None)
        out.pop("label", None)
    return out


def app_(a):
    if not isinstance(a, dict):
        raise Invalid("app is not an object")
    out = {"name": _text(a.get("name"), "App name", 30)}
    if a.get("icon"):
        if not isinstance(a["icon"], str) or not NAME_RE.match(a["icon"]):
            raise Invalid("App icon name is not valid")
        out["icon"] = a["icon"]
    if a.get("color"):
        if a["color"] not in COLORS:
            raise Invalid(f"Unknown color {a['color']!r}")
        out["color"] = a["color"]
    pages = a.get("pages")
    if not isinstance(pages, list) or not 1 <= len(pages) <= 12:
        raise Invalid(f"{out['name']}: needs 1 to 12 pages")
    out["pages"] = []
    for i, p in enumerate(pages):
        if not isinstance(p, dict):
            raise Invalid(f"{out['name']} › page {i + 1}: not an object")
        pname = _text(p.get("name"), f"{out['name']} › page {i + 1} name", 30)
        page = {"name": pname, "cols": _int(p.get("cols", 3), f"{out['name']} › {pname} columns", 1, 6)}
        if p.get("icon"):
            page["icon"] = p["icon"] if isinstance(p["icon"], str) and NAME_RE.match(p["icon"]) else None
            if not page["icon"]:
                page.pop("icon")
        ctls = p.get("controls", [])
        if not isinstance(ctls, list) or len(ctls) > 48:
            raise Invalid(f"{out['name']} › {pname}: up to 48 tiles")
        page["controls"] = []
        for j, c in enumerate(ctls):
            try:
                page["controls"].append(control(c))
            except Invalid as e:
                lbl = c.get("label") if isinstance(c, dict) else None
                raise Invalid(f"{out['name']} › {pname} › tile {j + 1}{f' ({lbl})' if lbl else ''}: {e}") from None
        out["pages"].append(page)
    return out


def validate(apps):
    """Clean list of apps, or raise Invalid with a readable path to the problem."""
    if not isinstance(apps, list) or not 1 <= len(apps) <= 40:
        raise Invalid("needs 1 to 40 apps")
    return [app_(a) for a in apps]


# ---------------------------------------------------------------- config file

def _flat(v):
    if isinstance(v, list):
        return "[ " + ", ".join(json.dumps(x, ensure_ascii=False) for x in v) + " ]" if v else "[]"
    return json.dumps(v, ensure_ascii=False)


def dumps(obj, indent=0):
    """JSON like the hand-written config: a tile (small flat object) stays on one line."""
    scalar = lambda v: not isinstance(v, (dict, list))
    flat_ok = lambda v: scalar(v) or (isinstance(v, list) and all(map(scalar, v)))
    if isinstance(obj, dict) and obj and all(map(flat_ok, obj.values())):
        line = "{ " + ", ".join(f"{json.dumps(k)}: {_flat(v)}" for k, v in obj.items()) + " }"
        if len(line) < 240:
            return line
    if not isinstance(obj, (dict, list)) or not obj or (isinstance(obj, list) and all(map(scalar, obj))):
        return _flat(obj)
    pad, inner = " " * indent, " " * (indent + 1)
    if isinstance(obj, list):
        return "[\n" + ",\n".join(inner + dumps(v, indent + 1) for v in obj) + "\n" + pad + "]"
    return "{\n" + ",\n".join(f"{inner}{json.dumps(k)}: {dumps(v, indent + 1)}" for k, v in obj.items()) + "\n" + pad + "}"


def backup_dir(path):
    return Path(path).resolve().parent / "backups"


def backup(path):
    path = Path(path)
    if not path.exists():
        return None
    d = backup_dir(path)
    d.mkdir(exist_ok=True)
    name = f"{path.stem}-{time.strftime('%Y%m%d-%H%M%S')}.json"
    (d / name).write_bytes(path.read_bytes())
    for old in sorted(d.glob(f"{path.stem}-*.json"))[:-MAX_BACKUPS]:
        old.unlink()
    return name


def write(path, cfg):
    path = Path(path)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(dumps(cfg) + "\n", encoding="utf-8")
    os.replace(tmp, path)   # atomic: the watcher never sees half a file


def save(path, apps):
    """Validate, back up the current file, write the new apps. Other settings are kept."""
    clean = validate(apps)
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    cfg.pop("pages", None)  # old single-game format is replaced by apps
    cfg["apps"] = clean
    name = backup(path)
    write(path, cfg)
    return name


def backups(path):
    d = backup_dir(path)
    stem = Path(path).stem
    out = []
    for f in sorted(d.glob(f"{stem}-*.json"), reverse=True) if d.is_dir() else []:
        try:
            apps = json.loads(f.read_text(encoding="utf-8")).get("apps", [])
            summary = ", ".join(a.get("name", "?") for a in apps)
        except (ValueError, OSError):
            summary = "(unreadable)"
        out.append({"name": f.name, "time": f.stat().st_mtime, "apps": summary})
    return out


def restore(path, name):
    d = backup_dir(path)
    f = d / name
    if not re.match(r"^[\w.-]+\.json$", name) or not f.is_file():
        raise Invalid("no such backup")
    data = json.loads(f.read_text(encoding="utf-8"))
    validate(data.get("apps"))
    backup(path)
    write(path, data)


# ---------------------------------------------------------------- presets

def preset_dir(path):
    return Path(path).resolve().parent / "presets"


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s[:40] or "preset"


def read_preset(data):
    """Accept a preset file, a bare app, or a whole config; return a list of clean apps."""
    if isinstance(data, dict) and data.get("rigplay") == "preset":
        data = data.get("app")
    if isinstance(data, dict) and "apps" in data:
        return validate(data["apps"])
    return [app_(data)]


def presets(path):
    d = preset_dir(path)
    out = []
    for f in sorted(d.glob("*.json")) if d.is_dir() else []:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            apps = read_preset(data)
        except (ValueError, OSError):
            continue
        meta = data if isinstance(data, dict) else {}
        out.append({"file": f.name, "name": apps[0]["name"], "icon": apps[0].get("icon"),
                    "color": apps[0].get("color"), "game": meta.get("game"), "author": meta.get("author"),
                    "pages": [p["name"] for p in apps[0]["pages"]]})
    return out


def save_preset(path, app, game=None, author=None):
    clean = app_(app)
    d = preset_dir(path)
    d.mkdir(exist_ok=True)
    base = slug(clean["name"])
    f, n = d / f"{base}.json", 2
    while f.exists():
        f, n = d / f"{base}-{n}.json", n + 1
    data = {"rigplay": "preset", "version": PRESET_VERSION}
    if game:
        data["game"] = _text(game, "Game", 60)
    if author:
        data["author"] = _text(author, "Author", 60)
    data["app"] = clean
    f.write_text(dumps(data) + "\n", encoding="utf-8")
    return f.name


# ---------------------------------------------------------------- HTTP

def setup(app, config_path, enabled=True):
    def guard(handler):
        async def wrapped(request):
            if not enabled:
                return web.json_response({"ok": False, "error": "Editing is turned off in config.json"}, status=403)
            try:
                return await handler(request)
            except Invalid as e:
                return web.json_response({"ok": False, "error": str(e)}, status=400)
            except (ValueError, KeyError, TypeError) as e:
                return web.json_response({"ok": False, "error": f"bad request: {e}"}, status=400)
        return wrapped

    async def body(request):
        if request.content_length and request.content_length > 512 * 1024:
            raise Invalid("too large")
        return await request.json()

    async def check(request):
        data = await body(request)
        return web.json_response({"ok": True, "apps": read_preset(data)})

    async def put_config(request):
        data = await body(request)
        name = save(config_path, data.get("apps"))
        print(f"* layout saved from the phone (backup: {name})", flush=True)
        return web.json_response({"ok": True, "backup": name})

    async def key_names(request):
        return web.json_response({"keys": sorted(keys.VK, key=lambda k: (len(k) > 1, k)), "media": sorted(keys.MEDIA)})

    async def list_backups(request):
        return web.json_response({"ok": True, "backups": backups(config_path)})

    async def do_restore(request):
        data = await body(request)
        restore(config_path, str(data.get("name", "")))
        print(f"* layout restored from {data.get('name')}", flush=True)
        return web.json_response({"ok": True})

    async def list_presets(request):
        return web.json_response({"ok": True, "presets": presets(config_path)})

    async def get_preset(request):
        name = request.match_info["name"]
        f = preset_dir(config_path) / name
        if not re.match(r"^[\w.-]+\.json$", name) or not f.is_file():
            raise Invalid("no such preset")
        data = json.loads(f.read_text(encoding="utf-8"))
        return web.json_response({"ok": True, "apps": read_preset(data), "file": data})

    async def post_preset(request):
        data = await body(request)
        name = save_preset(config_path, data.get("app"), data.get("game"), data.get("author"))
        print(f"* preset saved: presets/{name}", flush=True)
        return web.json_response({"ok": True, "file": name})

    app.router.add_post("/api/validate", guard(check))
    app.router.add_put("/api/config", guard(put_config))
    app.router.add_get("/api/keys", guard(key_names))
    app.router.add_get("/api/backups", guard(list_backups))
    app.router.add_post("/api/backups/restore", guard(do_restore))
    app.router.add_get("/api/presets", guard(list_presets))
    app.router.add_get("/api/presets/{name}", guard(get_preset))
    app.router.add_post("/api/presets", guard(post_preset))
