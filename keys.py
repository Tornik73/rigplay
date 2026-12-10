"""
Windows key sender (SendInput, no extra packages).

Key names, case-insensitive, combos joined with "+":
  a..z  0..9  f1..f24  num0..num9  enter esc space tab backspace
  up down left right  home end pageup pagedown insert delete
  shift ctrl alt  (and lshift/rshift/lctrl/rctrl/lalt/ralt)
  - = [ ] ; ' , . / \\ `
Media / system keys (work no matter which window has focus):
  volume_up volume_down mute play_pause next_track prev_track stop
Examples: "i", "shift+i", "ctrl+e", "num5", "volume_up".

Ordinary keys go out as scan codes, so DirectInput games (most sims) see them.
"""
import ctypes
import sys

VK = {
    "enter": 0x0D, "return": 0x0D, "esc": 0x1B, "escape": 0x1B, "space": 0x20, "tab": 0x09,
    "backspace": 0x08, "capslock": 0x14,
    "pageup": 0x21, "pagedown": 0x22, "end": 0x23, "home": 0x24,
    "left": 0x25, "up": 0x26, "right": 0x27, "down": 0x28,
    "insert": 0x2D, "delete": 0x2E, "del": 0x2E,
    "shift": 0xA0, "lshift": 0xA0, "rshift": 0xA1,
    "ctrl": 0xA2, "lctrl": 0xA2, "rctrl": 0xA3,
    "alt": 0xA4, "lalt": 0xA4, "ralt": 0xA5,
    "multiply": 0x6A, "add": 0x6B, "subtract": 0x6D, "decimal": 0x6E, "divide": 0x6F,
    ";": 0xBA, "=": 0xBB, ",": 0xBC, "-": 0xBD, ".": 0xBE, "/": 0xBF, "`": 0xC0,
    "[": 0xDB, "\\": 0xDC, "]": 0xDD, "'": 0xDE,
}
VK.update({chr(c).lower(): c for c in range(ord("A"), ord("Z") + 1)})
VK.update({str(d): 0x30 + d for d in range(10)})
VK.update({f"f{n}": 0x6F + n for n in range(1, 25)})
VK.update({f"num{d}": 0x60 + d for d in range(10)})

MEDIA = {
    "mute": 0xAD, "volume_mute": 0xAD, "volume_down": 0xAE, "volume_up": 0xAF,
    "next_track": 0xB0, "prev_track": 0xB1, "stop": 0xB2, "play_pause": 0xB3,
}

# keys that need the "extended" flag when sent as scan codes
EXTENDED = {0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E, 0xA3, 0xA5, 0x6F}


def parse(combo):
    """'shift+i' -> [0xA0, 0x49]; raises ValueError on unknown names."""
    out = []
    for part in str(combo).lower().replace(" ", "").split("+"):
        if part in MEDIA:
            out.append(MEDIA[part])
        elif part in VK:
            out.append(VK[part])
        else:
            raise ValueError(f"unknown key name: {part!r}")
    return out


def is_media(combo):
    return all(p in MEDIA for p in str(combo).lower().replace(" ", "").split("+"))


if sys.platform == "win32":
    from ctypes import wintypes

    INPUT_KEYBOARD = 1
    KEYEVENTF_EXTENDEDKEY = 0x0001
    KEYEVENTF_KEYUP = 0x0002
    KEYEVENTF_SCANCODE = 0x0008
    ULONG_PTR = ctypes.c_size_t

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                    ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD), ("wParamH", wintypes.WORD)]

    class _U(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", _U)]

    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _user32.SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
    _user32.MapVirtualKeyExW.argtypes = (wintypes.UINT, wintypes.UINT, wintypes.HKL)
    _user32.MapVirtualKeyExW.restype = wintypes.UINT
    _user32.LoadKeyboardLayoutW.argtypes = (wintypes.LPCWSTR, wintypes.UINT)
    _user32.LoadKeyboardLayoutW.restype = wintypes.HKL
    # Map keys with the US layout, so the same physical key is pressed
    # whichever input language (RU/UA/...) is active right now.
    _US = _user32.LoadKeyboardLayoutW("00000409", 0)

    def _send(vk, up):
        if vk in MEDIA.values():
            ki = KEYBDINPUT(wVk=vk, wScan=0, dwFlags=KEYEVENTF_EXTENDEDKEY | (KEYEVENTF_KEYUP if up else 0))
        else:
            scan = _user32.MapVirtualKeyExW(vk, 0, _US)  # MAPVK_VK_TO_VSC, US layout
            flags = KEYEVENTF_SCANCODE | (KEYEVENTF_EXTENDEDKEY if vk in EXTENDED else 0)
            ki = KEYBDINPUT(wVk=0, wScan=scan, dwFlags=flags | (KEYEVENTF_KEYUP if up else 0))
        inp = INPUT(type=INPUT_KEYBOARD, u=_U(ki=ki))
        _user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
else:
    def _send(vk, up):  # non-Windows: log only, so the server still runs for testing
        print(f"    [key {'up' if up else 'down'} 0x{vk:02X}]")


def down(combo):
    for vk in parse(combo):
        _send(vk, False)


def up(combo):
    for vk in reversed(parse(combo)):
        _send(vk, True)
