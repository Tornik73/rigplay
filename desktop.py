"""
RigPlay desktop app: this is what RigPlay.exe runs.

Starts the server in the background and shows a small window with a QR code.
Scan it with the phone camera and the button box opens; no typing addresses.

  python desktop.py              window
  python desktop.py --minimized  start minimized (used by "Start with Windows")
  python desktop.py --selftest   start, check the page and the API, exit (used by the release build)
"""
import asyncio
import os
import sys
import threading
import time
import urllib.request
import webbrowser

import server

SUPPORT_URL = "https://ko-fi.com/yehorkotelevets"

SELFTEST = "--selftest" in sys.argv
MINIMIZED = "--minimized" in sys.argv

# RigPlay.exe has no console: keep the server's messages in a log file next to config.json
if sys.stdout is None or server.FROZEN:
    server.DATA.mkdir(parents=True, exist_ok=True)
    LOG = server.DATA / "rigplay.log"
    sys.stdout = sys.stderr = open(LOG, "w", encoding="utf-8", buffering=1)
else:
    LOG = None

if sys.platform == "win32":
    try:  # sharp text and QR code on high-DPI screens
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def start_server():
    """Build the app (errors show up in the window) and run it on a background thread."""
    app, info = server.build()
    state = {"ready": threading.Event(), "error": None}

    def run():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(server.serve(app, info, started=state["ready"].set))
        except OSError as e:
            state["error"] = (f"Port {info['port']} is busy. Is RigPlay already running?"
                              if getattr(e, "errno", None) in (98, 10048) else str(e))
            print(f"! server: {e}", flush=True)
            state["ready"].set()

    threading.Thread(target=run, daemon=True, name="server").start()
    state["ready"].wait(10)
    return app, info, state


def selftest():
    app, info, state = start_server()
    if state["error"]:
        print("SELFTEST FAIL:", state["error"])
        return 1
    base = f"http://127.0.0.1:{info['port']}"
    ok = True
    for path, must in (("/", b"RigPlay"), ("/editor.js", b"layout editor"), ("/manifest.webmanifest", b"RigPlay"),
                       ("/api/presets", b'"ok": true'), ("/api/keys", b"num7")):
        try:
            body = urllib.request.urlopen(base + path, timeout=5).read()
            good = must in body
        except Exception as e:
            body, good = str(e).encode(), False
        print(f"{'ok  ' if good else 'FAIL'} {path}")
        ok &= good
    print("now playing:", server.media.AVAILABLE, "| mixer:", server.mixer.AVAILABLE, "| https:", bool(info["tls"]))
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------- start with Windows

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def autostart(enable=None):
    """Read or set the 'start with Windows' entry for RigPlay.exe."""
    if sys.platform != "win32" or not server.FROZEN:
        return None
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as k:
        if enable is True:
            winreg.SetValueEx(k, "RigPlay", 0, winreg.REG_SZ, f'"{sys.executable}" --minimized')
        elif enable is False:
            try:
                winreg.DeleteValue(k, "RigPlay")
            except FileNotFoundError:
                pass
        try:
            winreg.QueryValueEx(k, "RigPlay")
            return True
        except FileNotFoundError:
            return False


# ---------------------------------------------------------------- window

BG, CARD, TEXT, DIM, BLUE, GREEN, RED = "#000000", "#1c1c1e", "#ffffff", "#98989f", "#0a84ff", "#30d158", "#ff453a"
FONT = "Segoe UI" if sys.platform == "win32" else "Helvetica"


def window(app, info, state):
    import tkinter as tk
    import qrcode

    root = tk.Tk()
    root.title("RigPlay")
    root.configure(bg=BG, padx=28, pady=22)
    root.resizable(False, False)
    try:
        root.iconphoto(True, tk.PhotoImage(file=str(server.HERE / "pwa" / "icon-192.png")))
    except tk.TclError:
        pass

    def label(parent, text="", size=11, color=TEXT, bold=False, **kw):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color, font=(FONT, size, "bold" if bold else "normal"), **kw)

    def button(parent, text, cmd, primary=False):
        b = tk.Label(parent, text=text, bg=BLUE if primary else "#2c2c2e", fg=TEXT, font=(FONT, 10, "bold"),
                     padx=14, pady=7, cursor="hand2")
        b.bind("<Button-1>", lambda e: cmd())
        b.bind("<Enter>", lambda e: b.configure(bg="#3a3a3c" if not primary else "#409cff"))
        b.bind("<Leave>", lambda e: b.configure(bg=BLUE if primary else "#2c2c2e"))
        return b

    label(root, "RigPlay", 20, bold=True).pack()
    body = tk.Frame(root, bg=BG)
    label(body, "Scan with your phone camera to open the button box", 10, DIM).pack(pady=(0, 14))

    # QR code, drawn on a canvas (no image libraries needed)
    target = {"url": info["url"]}
    size = 264
    qr_box = tk.Frame(body, bg="#ffffff", padx=14, pady=14)
    qr_box.pack()
    canvas = tk.Canvas(qr_box, width=size, height=size, bg="#ffffff", highlightthickness=0)
    canvas.pack()

    def draw_qr():
        canvas.delete("all")
        qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
        qr.add_data(target["url"])
        qr.make(fit=True)
        m = qr.get_matrix()
        cell = size / len(m)
        for y, line in enumerate(m):
            for x, on in enumerate(line):
                if on:
                    canvas.create_rectangle(x * cell, y * cell, (x + 1) * cell, (y + 1) * cell, fill="#000", width=0)

    draw_qr()

    addr = tk.Entry(body, justify="center", relief="flat", bg=BG, fg=TEXT, readonlybackground=BG,
                    font=(FONT, 15, "bold"), insertbackground=TEXT, highlightthickness=0)
    addr.pack(fill="x", pady=(14, 2))

    def show_url():
        addr.configure(state="normal")
        addr.delete(0, "end")
        addr.insert(0, target["url"].replace("http://", ""))
        addr.configure(state="readonly")
    show_url()

    status = tk.Frame(body, bg=BG)
    status.pack(pady=(2, 10))
    dot = tk.Canvas(status, width=10, height=10, bg=BG, highlightthickness=0)
    dot.pack(side="left", padx=(0, 6))
    status_text = label(status, "", 10, DIM)
    status_text.pack(side="left")

    hint = label(body, "Phone and PC must be on the same Wi-Fi.\nTo install it as an app: on the phone, Home screen \u2192 Install App.",
                 9, DIM, justify="center")
    hint.pack(pady=(0, 12))

    row = tk.Frame(body, bg=BG)
    row.pack()
    button(row, "Open in browser", lambda: webbrowser.open(f"http://127.0.0.1:{info['port']}")).pack(side="left")
    button(row, "Open folder", lambda: open_path(server.DATA)).pack(side="left", padx=8)
    if LOG:
        button(row, "Log", lambda: open_path(LOG)).pack(side="left")

    auto = autostart()
    if auto is not None:
        var = tk.BooleanVar(value=auto)
        tk.Checkbutton(body, text="Start with Windows", variable=var, command=lambda: var.set(bool(autostart(var.get()))),
                       bg=BG, fg=TEXT, selectcolor=CARD, activebackground=BG, activeforeground=TEXT,
                       font=(FONT, 10), highlightthickness=0, bd=0).pack(pady=(12, 0))

    support = label(body, "♥  Support RigPlay on Ko-fi", 9, DIM, cursor="hand2")
    support.pack(pady=(14, 0))
    support.bind("<Button-1>", lambda e: webbrowser.open(SUPPORT_URL))
    support.bind("<Enter>", lambda e: support.configure(fg="#ff5e5b"))
    support.bind("<Leave>", lambda e: support.configure(fg=DIM))

    if server.FIRST_RUN and not state["error"]:
        welcome(root, label, button, body.pack)
    else:
        body.pack()

    def tick():
        if state["error"]:
            color, text = RED, state["error"]
        else:
            n = len(app["live"].box.clients)
            color, text = (GREEN, f"{n} phone{'s' if n != 1 else ''} connected") if n else ("#ff9f0a", "Waiting for a phone…")
        dot.delete("all")
        dot.create_oval(1, 1, 9, 9, fill=color, width=0)
        status_text.configure(text=text, fg=TEXT if color == GREEN else DIM)
        root.after(1000, tick)
    tick()

    def quit_app():
        try:
            box = app["live"].box
            for ctl_id, which in list(box.held):   # never leave a key held down
                box.backend.release(box.controls[ctl_id], which)
        finally:
            os._exit(0)
    root.protocol("WM_DELETE_WINDOW", quit_app)
    if MINIMIZED:
        root.iconify()
    root.mainloop()


def welcome(root, label, button, done):
    """First run: tick the apps to set up (only Music by default), then show the QR code."""
    import tkinter as tk
    page = tk.Frame(root, bg=BG)
    page.pack()
    label(page, "Which apps do you want on the phone?", 11).pack(pady=(4, 2))
    label(page, "You can add or change apps later on the phone: Home › Customize.", 9, DIM).pack(pady=(0, 14))

    picks = []
    for file, name, game in server.starter_apps():
        var = tk.BooleanVar(value=name == server.STARTER_APP)
        row = tk.Frame(page, bg=CARD, padx=14, pady=8)
        row.pack(fill="x", pady=3)
        tk.Checkbutton(row, text=name, variable=var, bg=CARD, fg=TEXT, selectcolor=BG, activebackground=CARD,
                       activeforeground=TEXT, font=(FONT, 11, "bold"), highlightthickness=0, bd=0,
                       anchor="w").pack(fill="x")
        if game:
            label(row, game, 9, DIM, anchor="w").pack(fill="x", padx=(26, 0))
        picks.append((file, var))

    error = label(page, "", 9, RED)
    error.pack(pady=(8, 0))

    def go():
        files = [f for f, v in picks if v.get()]
        if not files:
            error.configure(text="Pick at least one app.")
            return
        try:
            server.set_apps(files)
        except Exception as e:   # a broken preset file must not block the start
            print(f"! first run: {type(e).__name__}: {e}", flush=True)
        page.destroy()
        done()
    button(page, "Continue", go, primary=True).pack(pady=(10, 0))


def open_path(p):
    if sys.platform == "win32":
        os.startfile(p)
    else:
        webbrowser.open(p.as_uri())


def fatal(msg):
    print("! " + msg, flush=True)
    try:
        import tkinter as tk
        from tkinter import messagebox
        tk.Tk().withdraw()
        messagebox.showerror("RigPlay", msg)
    except Exception:
        pass
    sys.exit(1)


def main():
    if SELFTEST:
        code = selftest()
        if LOG:
            sys.stdout.flush()
            sys.__stdout__ and sys.__stdout__.write(LOG.read_text(encoding="utf-8"))
        os._exit(code)
    try:
        app, info, state = start_server()
    except Exception as e:
        fatal(f"RigPlay couldn't start:\n{type(e).__name__}: {e}\n\nConfig: {server.CONFIG_PATH}")
    window(app, info, state)


if __name__ == "__main__":
    main()
