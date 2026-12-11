"""Local web UI. Standard library only; listens on 127.0.0.1 and nowhere else."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from pathlib import Path

from . import __version__, core
from .jobs import JobManager


def _open_folder(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        os.startfile(path)  # noqa: S606
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def _text(value, limit: int) -> str | None:
    return str(value)[:limit] if isinstance(value, str) and value.strip() else None


def _https(value) -> str | None:
    """Only plain https image links from the preview; anything else is dropped."""
    return value if isinstance(value, str) and value.startswith("https://") and len(value) < 2048 else None


EXTENSION_ORIGINS = ("chrome-extension://", "moz-extension://", "safari-web-extension://")
EXTENSION_PATHS = {"/api/info", "/api/download", "/api/jobs"}


def make_handler(manager: JobManager, port: int, on_quit=None, updates=None):
    page = resources.files("yoinkit").joinpath("static/index.html").read_bytes()
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        server_version = f"yoinkit/{__version__}"

        def log_message(self, *args) -> None:  # keep the terminal quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str = "application/json") -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if self._from_extension():
                self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
                self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code: int, data) -> None:
            self._send(code, json.dumps(data).encode())

        def _from_extension(self) -> bool:
            return (self.headers.get("Origin") or "").startswith(EXTENSION_ORIGINS)

        def _trusted(self) -> bool:
            # Blocks DNS-rebinding and cross-site requests from other web pages.
            if self.headers.get("Host") not in allowed_hosts:
                return False
            origin = self.headers.get("Origin")
            if origin is None or origin.split("://", 1)[-1] in allowed_hosts:
                return True
            # The yoinkit browser extension may look up links and start downloads, nothing else.
            return self._from_extension() and self.path in EXTENSION_PATHS

        def _set_folder(self, data: dict) -> None:
            from . import settings

            try:
                if data.get("pick"):
                    chosen = settings.pick_folder(manager.output_dir)
                    if chosen is None:
                        return self._json(200, {"output": str(manager.output_dir), "cancelled": True})
                else:
                    chosen = data.get("path") or ""
                folder = settings.usable_folder(chosen)
            except (ValueError, RuntimeError) as exc:
                return self._json(400, {"error": str(exc), "type_path": isinstance(exc, RuntimeError)})
            manager.output_dir = folder
            settings.save(output_dir=str(folder))
            return self._json(200, {"output": str(folder)})

        def do_OPTIONS(self) -> None:  # CORS preflight from the extension
            if not self._trusted() or not self._from_extension():
                return self._json(403, {"error": "forbidden"})
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
            self.send_header("Access-Control-Allow-Methods", "GET, POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Max-Age", "600")
            self.send_header("Vary", "Origin")
            self.end_headers()

        def _body(self) -> dict:
            length = int(self.headers.get("Content-Length") or 0)
            try:
                return json.loads(self.rfile.read(min(length, 65536)) or b"{}")
            except json.JSONDecodeError:
                return {}

        def do_GET(self) -> None:
            if not self._trusted():
                return self._json(403, {"error": "forbidden"})
            if self.path == "/":
                return self._send(200, page, "text/html; charset=utf-8")
            if self.path == "/api/jobs":
                return self._json(200, {"jobs": manager.list(), "output": str(manager.output_dir),
                                        "update": updates.status() if updates else None})
            self._json(404, {"error": "not found"})

        def do_POST(self) -> None:
            if not self._trusted():
                return self._json(403, {"error": "forbidden"})
            data = self._body()
            if self.path == "/api/download":
                url = core.find_url(str(data.get("url", ""))) or str(data.get("url", ""))
                limit = data.get("limit")
                try:
                    limit = int(limit) if limit else None
                    job = manager.submit(url, str(data.get("quality", "best")), limit=limit,
                                         whole_list=bool(data.get("whole_list")),
                                         title=_text(data.get("title"), 300), thumbnail=_https(data.get("thumbnail")))
                except ValueError as exc:
                    return self._json(400, {"error": str(exc)})
                return self._json(200, job.to_dict())
            if self.path == "/api/info":
                url = core.find_url(str(data.get("url", "")))
                if not url:
                    return self._json(400, {"error": "Paste a YouTube, Instagram, X or TikTok link."})
                try:
                    info = core.fetch_info(url, manager.cookies_from_browser)
                except Exception as exc:  # noqa: BLE001
                    return self._json(400, {"error": str(exc).replace("ERROR: ", "")})
                return self._json(200, {**info, "url": url, "platform": core.detect_platform(url)})
            if self.path == "/api/folder":
                return self._set_folder(data)
            if self.path == "/api/skip":
                manager.cancel_pending(int(data.get("group") or 0))
                return self._json(200, {"ok": True})
            if self.path == "/api/open":
                _open_folder(manager.output_dir)
                return self._json(200, {"ok": True})
            if self.path == "/api/quit" and on_quit:
                self._json(200, {"ok": True})
                threading.Thread(target=on_quit, daemon=True).start()
                return
            if self.path == "/api/clear":
                manager.clear_done()
                return self._json(200, {"ok": True})
            self._json(404, {"error": "not found"})

    return Handler


class _Server(ThreadingHTTPServer):
    # On Windows, SO_REUSEADDR lets a second process bind the same port and steal requests.
    allow_reuse_address = sys.platform != "win32"
    daemon_threads = True

    def handle_error(self, request, client_address) -> None:
        # The page cancels a link lookup when the link changes; that's not worth a traceback.
        if isinstance(sys.exc_info()[1], ConnectionError):
            return
        super().handle_error(request, client_address)


def serve(port: int = 8765, open_browser: bool = True, tray: bool = True, update_check: bool = True,
          **manager_kwargs) -> None:
    from .updates import UpdateChecker

    url = f"http://127.0.0.1:{port}/"
    manager = JobManager(**manager_kwargs)
    updates = UpdateChecker(update_check)
    tray_run = None

    def quit_all() -> None:
        server.shutdown()
        if tray_run:
            tray_run.stop()

    try:
        server = _Server(("127.0.0.1", port), make_handler(manager, port, on_quit=quit_all, updates=updates))
    except OSError:
        # Most likely yoinkit is already open (e.g. the app was opened twice).
        print(f"Port {port} is busy, so yoinkit is probably already running. Opening {url}")
        if open_browser:
            webbrowser.open(url)
        return
    updates.start()
    if tray:
        from . import tray as tray_icon

        tray_run = tray_icon.start(url, manager, lambda: _open_folder(manager.output_dir), server.shutdown)

    print(f"yoinkit is running at {url}")
    print(f"Saving to {manager.output_dir}")
    if open_browser:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        if tray_run:
            print("Use the yoinkit icon in the system tray (or menu bar) to open or quit it.")
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            tray_icon.hide_own_console()
            if not tray_run():  # tray failed to show: keep serving until Quit on the page
                print("(No system tray here. Press Ctrl+C or use Quit on the page to stop.)")
                while worker.is_alive():
                    worker.join(0.5)
        else:
            print("Press Ctrl+C to stop.")
            server.serve_forever()
    except KeyboardInterrupt:
        if tray_run:
            server.shutdown()
    finally:
        server.server_close()
        print("yoinkit stopped.")
