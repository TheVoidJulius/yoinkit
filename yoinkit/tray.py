"""System tray (Windows, Linux) and menu bar (macOS) icon for the running app.

The tray owns the main thread (macOS requires that); the web server runs in a background thread.
If no tray is available (no desktop, missing libraries), `start` returns None and the caller
keeps the old behaviour of serving in the foreground.
"""

from __future__ import annotations

import sys
import threading
import webbrowser
from typing import Callable

FILM = (59, 42, 30, 255)
TABLE = (238, 242, 243, 255)
MARKER = (211, 36, 43, 255)


def icon_image(size: int = 256, busy: bool = False):
    """The yoinkit mark: a film frame with a red play triangle. `busy` adds a red progress notch."""
    from PIL import Image, ImageDraw

    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.2), fill=FILM)
    # sprocket holes along the top and bottom rebates
    n = 7 if s >= 48 else 4
    hole_w = s * (0.07 if n == 7 else 0.11)
    gap = (s * 0.8 - hole_w) / (n - 1)
    for i in range(n):
        x = s * 0.1 + i * gap
        for y in (s * 0.07, s * 0.86):
            d.rounded_rectangle((x, y, x + hole_w, y + s * 0.07), radius=max(1, int(s * 0.015)), fill=TABLE)
    d.rectangle((s * 0.16, s * 0.22, s * 0.84, s * 0.78), fill=TABLE)
    d.polygon([(s * 0.41, s * 0.34), (s * 0.41, s * 0.66), (s * 0.66, s * 0.5)], fill=MARKER)
    if busy:
        r = s * 0.17
        d.ellipse((s - 2 * r - 2, s - 2 * r - 2, s - 2, s - 2), fill=MARKER, outline=TABLE, width=max(2, s // 40))
    return img


def _notify(icon, title: str, message: str) -> None:
    if getattr(icon, "HAS_NOTIFICATION", False):
        try:
            icon.notify(message[:200], title)
        except Exception:
            pass


def _watch_jobs(icon, manager, stop: threading.Event) -> None:
    """Keep the tooltip current and announce finished downloads."""
    seen: dict[int, str] = {}
    first = True
    busy_shown = None
    while not stop.wait(1.0):
        try:
            jobs = manager.list()
        except Exception:
            continue
        active = [j for j in jobs if not j["group"] and j["status"] in ("queued", "listing", "downloading", "processing")]
        busy = bool(active)
        icon.title = f"yoinkit: {len(active)} downloading" if busy else "yoinkit"
        if busy != busy_shown:
            icon.icon = icon_image(64, busy)
            busy_shown = busy
        for j in jobs:
            if j["group"]:
                continue  # list items are announced together with their list
            before, now = seen.get(j["id"]), j["status"]
            seen[j["id"]] = now
            if first or before == now or now not in ("finished", "error"):
                continue
            name = j["title"] or j["url"]
            if j["kind"] == "list":
                if now == "finished":
                    _notify(icon, "Saved", f"{j.get('done', 0)} of {j['total']} from {name}")
                else:
                    _notify(icon, "Couldn't download the list", j.get("error") or name)
            elif now == "finished":
                count = len(j["files"])
                _notify(icon, "Saved", f"{count} files from {name}" if count > 1 else name)
            elif j.get("error") != "Skipped":
                _notify(icon, "Download failed", f"{name}: {j.get('error') or ''}")
        first = False


def hide_own_console() -> None:
    """On Windows, hide the console window if it was opened just for us (a double-click).

    A console shared with a terminal the user started from is left alone.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes

        kernel = ctypes.windll.kernel32
        procs = (ctypes.c_uint * 4)()
        if kernel.GetConsoleProcessList(procs, 4) <= 1 + int(getattr(sys, "frozen", False)):
            hwnd = kernel.GetConsoleWindow()
            if hwnd:
                ctypes.windll.user32.ShowWindow(hwnd, 0)  # SW_HIDE
    except Exception:
        pass


def start(url: str, manager, open_folder: Callable[[], None], shutdown: Callable[[], None]):
    """Create the tray icon. Returns a `run()` callable that blocks until Quit, or None if unavailable."""
    try:
        import pystray
    except Exception:  # no display, or the libraries are missing
        return None

    stop = threading.Event()

    def open_app(icon=None, item=None):
        webbrowser.open(url)

    def quit_app(icon, item=None):
        stop.set()
        shutdown()
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Open yoinkit", open_app, default=True),
        pystray.MenuItem("Open downloads folder", lambda icon, item: open_folder()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit yoinkit", quit_app),
    )
    try:
        icon = pystray.Icon("yoinkit", icon_image(64), "yoinkit", menu)
    except Exception:
        return None

    def setup(icon):
        icon.visible = True
        threading.Thread(target=_watch_jobs, args=(icon, manager, stop), daemon=True).start()

    def run() -> bool:
        """Block until the user quits. Returns False if the tray couldn't be shown."""
        try:
            icon.run(setup=setup)
            return True
        except Exception:
            return False

    def stop_from_page() -> None:
        stop.set()
        try:
            icon.stop()
        except Exception:
            pass

    run.stop = stop_from_page  # type: ignore[attr-defined]
    return run

