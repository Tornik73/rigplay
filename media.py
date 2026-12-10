"""
"Now playing" from Windows (the same info as the volume flyout / lock screen):
title, artist, cover art, play state and position from whichever player is active
(Spotify, browsers with YouTube/Yandex Music, Apple Music, VLC, ...).

Needs (Windows only):  pip install winrt-runtime winrt-Windows.Media.Control
                                   winrt-Windows.Storage.Streams winrt-Windows.Foundation
Without them the server still runs; the music screen just shows "No media info"
and the buttons fall back to media keys.
"""
import datetime
import hashlib

import keys

try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as Manager,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as Status,
    )
    from winrt.windows.storage.streams import Buffer, InputStreamOptions
    AVAILABLE = True
    IMPORT_ERROR = None
except ImportError as e:
    AVAILABLE = False
    IMPORT_ERROR = str(e)


class NowPlaying:
    def __init__(self):
        self.manager = None
        self.art = b""          # current cover, JPEG/PNG bytes
        self.art_id = ""
        self._art_key = None
        self.state = {"ok": False}
        self._last_err = None

    async def _session(self):
        if not AVAILABLE:
            return None
        if self.manager is None:
            self.manager = await Manager.request_async()
        # prefer a player that is actually playing (Windows' "current" one can be a paused app)
        sessions = list(self.manager.get_sessions())
        for s in sessions:
            info = s.get_playback_info()
            if info and info.playback_status == Status.PLAYING:
                return s
        return self.manager.get_current_session() or (sessions[0] if sessions else None)

    async def poll(self):
        """Returns the current state dict (also stored in self.state)."""
        try:
            s = await self._session()
            if s is None:
                self.state = {"ok": AVAILABLE, "title": "", "artist": "", "playing": False}
                return self.state
            props = await s.try_get_media_properties_async()
            info = s.get_playback_info()
            tl = s.get_timeline_properties()
            title = props.title if props else ""
            artist = props.artist if props else ""
            key = (s.source_app_user_model_id, title, artist)
            if key != self._art_key:
                self._art_key = key
                self.art = await self._read_art(props) if props else b""
                self.art_id = hashlib.md5(self.art).hexdigest()[:10] if self.art else ""
            playing = info.playback_status == Status.PLAYING
            dur = tl.end_time.total_seconds() if tl else 0
            pos = tl.position.total_seconds() if tl else 0
            # Windows reports the position as of its last update: add the time since then
            try:
                if playing and tl and tl.last_updated_time:
                    age = (datetime.datetime.now(datetime.timezone.utc) - tl.last_updated_time).total_seconds()
                    if 0 < age < 3600:
                        pos = min(dur or pos + age, pos + age)
            except Exception:
                pass
            try:
                can_seek = bool(info.controls.is_playback_position_enabled)
            except Exception:
                can_seek = False
            self.state = {
                "ok": True,
                "title": title,
                "artist": artist,
                "album": props.album_title if props else "",
                "app": _app_name(s.source_app_user_model_id),
                "playing": playing,
                "canSeek": can_seek,
                "pos": pos,
                "dur": dur,
                "art": self.art_id,
            }
        except Exception as e:  # a player closing mid-call etc.: report nothing, log once
            msg = f"{type(e).__name__}: {e}"
            if msg != self._last_err:
                self._last_err = msg
                print(f"  ! now playing: {msg}", flush=True)
            self.manager = None  # re-create on next poll
            self.state = {"ok": AVAILABLE, "title": "", "artist": "", "playing": False, "err": msg}
        return self.state

    @staticmethod
    async def _read_art(props):
        if not props.thumbnail:
            return b""
        stream = await props.thumbnail.open_read_async()
        size = int(stream.size)
        if not size:
            return b""
        buf = Buffer(size)
        await stream.read_async(buf, size, InputStreamOptions.READ_AHEAD)
        return bytes(buf)[: buf.length]

    async def command(self, cmd, pos=None):
        """prev / toggle / next / seek: ask the player directly, fall back to media keys."""
        s = await self._session() if AVAILABLE else None
        if cmd == "seek":
            if s is not None and pos is not None:
                await s.try_change_playback_position_async(int(float(pos) * 10_000_000))  # 100 ns ticks
            return
        if s is not None:
            op = {"prev": s.try_skip_previous_async, "toggle": s.try_toggle_play_pause_async,
                  "next": s.try_skip_next_async}[cmd]
            if await op():
                return
        k = {"prev": "prev_track", "toggle": "play_pause", "next": "next_track"}[cmd]
        keys.down(k)
        keys.up(k)


def _app_name(aumid):
    a = (aumid or "").lower()
    for needle, name in (("spotify", "Spotify"), ("chrome", "Chrome"), ("msedge", "Edge"),
                         ("firefox", "Firefox"), ("opera", "Opera"), ("yandex", "Yandex"),
                         ("applemusic", "Apple Music"), ("zune", "Media Player"), ("vlc", "VLC")):
        if needle in a:
            return name
    return aumid.split("!")[0].split("\\")[-1].replace(".exe", "") if aumid else ""


if __name__ == "__main__":
    # Diagnostics: python media.py
    import asyncio

    async def main():
        if not AVAILABLE:
            print("winrt packages are not installed for this Python:", IMPORT_ERROR)
            print("Run:  python -m pip install -r requirements.txt")
            return
        m = await Manager.request_async()
        sessions = list(m.get_sessions())
        print(f"{len(sessions)} media session(s):")
        for s in sessions:
            p = await s.try_get_media_properties_async()
            st = s.get_playback_info().playback_status
            print(f"  {s.source_app_user_model_id:<40} {getattr(st, 'name', st)!s:<8} {p.artist if p else ''} - {p.title if p else ''}")
        np = NowPlaying()
        print("Shown on the phone:", await np.poll())

    asyncio.run(main())
