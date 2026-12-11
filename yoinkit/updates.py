"""Check GitHub once a day for a newer yoinkit, so people know to update when sites change.

The only thing sent is a plain request for the latest release's version number.
Turn it off with --no-update-check.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.request

from . import __version__, settings

LATEST = "https://api.github.com/repos/TheVoidJulius/yoinkit/releases/latest"
RELEASES = "https://github.com/TheVoidJulius/yoinkit/releases/latest"
DAY = 24 * 3600


def _parse(version: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", version)[:3]) or (0,)


def newer(latest: str, current: str = __version__) -> bool:
    return _parse(latest) > _parse(current)


def _fetch() -> str | None:
    req = urllib.request.Request(LATEST, headers={"Accept": "application/vnd.github+json",
                                                  "User-Agent": f"yoinkit/{__version__}"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return str(json.load(r).get("tag_name") or "").lstrip("v") or None


class UpdateChecker:
    """Holds the latest known version; checks in the background at most once a day."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.latest: str | None = None
        cached = settings.load().get("update") or {}
        if isinstance(cached, dict) and isinstance(cached.get("latest"), str):
            self.latest = cached["latest"]
            self._checked = float(cached.get("checked") or 0)
        else:
            self._checked = 0.0

    def start(self) -> None:
        if self.enabled:
            threading.Thread(target=self._loop, daemon=True, name="yoinkit-updates").start()

    def _loop(self) -> None:
        while True:
            wait = self._checked + DAY - time.time()
            if wait > 0:
                time.sleep(min(wait, DAY))
                continue
            try:
                latest = _fetch()
            except Exception:  # offline, rate-limited: try again in an hour
                self._checked = time.time() - DAY + 3600
                continue
            self._checked = time.time()
            if latest:
                self.latest = latest
                try:
                    settings.save(update={"latest": latest, "checked": self._checked})
                except OSError:
                    pass

    def status(self) -> dict | None:
        """{"version", "url"} when a newer release exists, else None."""
        if self.enabled and self.latest and newer(self.latest):
            return {"version": self.latest, "url": RELEASES}
        return None
