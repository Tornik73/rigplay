"""
Volume control through the Windows mixer (pycaw):
  - master volume of the default speakers;
  - per-app volume, the same sliders as in Windows "Volume mixer"
    (e.g. the browser that plays YouTube, the game, Spotify).

All COM calls run on one dedicated thread, so they never clash with the
event loop or with the winrt media code.

Diagnostics:  python mixer.py   -> lists the apps that currently have audio sessions
"""
import asyncio
import concurrent.futures
import sys

_pool = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="mixer")
_err = None


def _init():
    global AudioUtilities, _err
    try:
        import comtypes  # noqa: F401  (initialises COM on this thread)
        from pycaw.pycaw import AudioUtilities  # noqa: F811
    except Exception as e:  # not Windows, or pycaw not installed
        _err = f"{type(e).__name__}: {e}"


AudioUtilities = None
AVAILABLE = sys.platform == "win32"
if AVAILABLE:
    _pool.submit(_init).result()
    AVAILABLE = _err is None


def _norm(apps):
    return {a.lower() for a in (apps or [])}


def _sessions(apps):
    names = _norm(apps)
    out = []
    for s in AudioUtilities.GetAllSessions():
        p = s.Process
        # exact process name ("chrome.exe") or a part of it ("rally")
        if p is not None and any(n in p.name().lower() for n in names):
            out.append(s)
    return out


def _get(target):
    """Level 0..1, or None if the app has no audio session right now."""
    if target == "master":
        return float(AudioUtilities.GetSpeakers().EndpointVolume.GetMasterVolumeLevelScalar())
    levels = [s.SimpleAudioVolume.GetMasterVolume() for s in _sessions(target)]
    return float(max(levels)) if levels else None


def _set(target, level=None, delta=None):
    if target == "master":
        ep = AudioUtilities.GetSpeakers().EndpointVolume
        cur = ep.GetMasterVolumeLevelScalar()
        new = min(1.0, max(0.0, level if level is not None else cur + delta))
        ep.SetMasterVolumeLevelScalar(new, None)
        return new
    sess = _sessions(target)
    if not sess:
        return None
    cur = max(s.SimpleAudioVolume.GetMasterVolume() for s in sess)
    new = min(1.0, max(0.0, level if level is not None else cur + delta))
    for s in sess:  # browsers often have several sessions: move them together
        s.SimpleAudioVolume.SetMasterVolume(new, None)
    return new


def _list():
    rows = []
    for s in AudioUtilities.GetAllSessions():
        p = s.Process
        rows.append((p.name() if p else "(system sounds)", round(s.SimpleAudioVolume.GetMasterVolume() * 100)))
    return rows


async def get(target):
    if not AVAILABLE:
        return None
    return await asyncio.get_running_loop().run_in_executor(_pool, _get, target)


async def set_level(target, level=None, delta=None):
    if not AVAILABLE:
        return None
    return await asyncio.get_running_loop().run_in_executor(_pool, lambda: _set(target, level, delta))


def error():
    return _err


if __name__ == "__main__":
    if not AVAILABLE:
        print("Mixer not available:", _err or "Windows only")
        sys.exit(1)
    print(f"Master volume: {round(_pool.submit(_get, 'master').result() * 100)}%")
    print("Apps with sound right now (use these names in config.json \"apps\"):")
    for name, vol in _pool.submit(_list).result():
        print(f"  {name:<30} {vol}%")
