"""A small background queue that the web UI and clipboard watcher share."""

from __future__ import annotations

import itertools
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

from . import core, lists


@dataclass
class Job:
    id: int
    url: str
    quality: str
    platform: str | None
    status: str = "queued"  # queued, downloading, processing, finished, error
    percent: float = 0.0
    speed: float | None = None
    eta: int | None = None
    title: str | None = None
    files: list[str] = field(default_factory=list)
    error: str | None = None
    created: float = field(default_factory=time.time)
    kind: str = "item"  # "item", or "list" for a playlist/channel/profile that holds other jobs
    group: int | None = None  # the list job this item belongs to
    folder: str | None = None  # subfolder for items of a list
    thumbnail: str | None = None
    total: int = 0  # list jobs: how many items were queued

    def to_dict(self) -> dict:
        return asdict(self)


class JobManager:
    def __init__(
        self,
        output_dir: str | Path = core.DEFAULT_OUTPUT,
        cookies_from_browser: str | None = None,
        compatible: bool = False,
        workers: int = 2,
        on_change: Callable[[Job], None] | None = None,
    ):
        self.output_dir = Path(output_dir).expanduser()
        self.cookies_from_browser = cookies_from_browser
        self.compatible = compatible
        self.on_change = on_change
        self._pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="yoinkit")
        self._jobs: dict[int, Job] = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def submit(self, url: str, quality: str = "best", limit: int | None = None, whole_list: bool = False,
               title: str | None = None, thumbnail: str | None = None) -> Job:
        """Queue a link. Playlists, channels and profiles become a list job holding one job per item.

        `whole_list` downloads the playlist a YouTube watch?v=…&list=… link was opened from.
        `limit` keeps only the newest N items of a list (None = all).
        """
        url = url.strip()
        platform = core.detect_platform(url)
        if not platform:
            raise ValueError("That link isn't from YouTube, Instagram, X/Twitter or TikTok.")
        core.format_for(quality)  # validates the preset
        list_url = lists.playlist_of(url) if whole_list else None
        if list_url or lists.classify(url):
            return self._submit_list(list_url or url, quality, platform, limit)
        return self._add(Job(next(self._ids), url, quality, platform, title=title, thumbnail=thumbnail))

    def _add(self, job: Job) -> Job:
        with self._lock:
            self._jobs[job.id] = job
        self._notify(job)
        self._pool.submit(self._run, job)
        return job

    def _submit_list(self, url: str, quality: str, platform: str, limit: int | None) -> Job:
        job = Job(next(self._ids), url, quality, platform, status="listing", kind="list")
        with self._lock:
            self._jobs[job.id] = job
        self._notify(job)
        threading.Thread(target=self._expand, args=(job, limit), daemon=True).start()
        return job

    def _expand(self, job: Job, limit: int | None) -> None:
        try:
            listing = lists.read(job.url, limit, self.cookies_from_browser)
        except Exception as exc:  # noqa: BLE001
            job.status, job.error = "error", _clean_error(str(exc), job.platform)
            self._notify(job)
            return
        job.title, job.thumbnail, job.total = listing.title, listing.thumbnail, len(listing.entries)
        job.status = "queued"
        self._notify(job)
        for entry in listing.entries:
            item = Job(next(self._ids), entry["url"], job.quality, job.platform, title=entry.get("title"),
                       group=job.id, folder=listing.title, thumbnail=entry.get("thumbnail"))
            self._add(item)

    def list(self) -> list[dict]:
        with self._lock:
            jobs = sorted(self._jobs.values(), key=lambda j: -j.id)
            out = []
            for j in jobs:
                d = j.to_dict()
                if j.kind == "list" and j.status not in ("listing", "error"):
                    kids = [k for k in jobs if k.group == j.id]
                    done = sum(k.status == "finished" for k in kids)
                    failed = sum(k.status == "error" for k in kids)
                    active = [k for k in kids if k.status in ("downloading", "processing")]
                    d.update(done=done, failed=failed)
                    finished_part = done + failed + sum(k.percent / 100 for k in active)
                    d["percent"] = round(100 * finished_part / max(len(kids), 1), 1)
                    if kids and done + failed == len(kids):
                        d["status"] = "finished" if done else "error"
                    elif active:
                        d["status"] = "downloading"
                    d["speed"] = sum(k.speed or 0 for k in active) or None
                out.append(d)
            return out

    def clear_done(self) -> None:
        with self._lock:
            def finished(j: Job) -> bool:
                if j.kind == "list":
                    kids = [k for k in self._jobs.values() if k.group == j.id]
                    return j.status == "error" or (j.status != "listing" and
                                                   all(k.status in ("finished", "error") for k in kids))
                return j.status in ("finished", "error")
            gone = {k for k, j in self._jobs.items() if finished(j)}
            self._jobs = {k: j for k, j in self._jobs.items() if k not in gone and j.group not in gone}

    def cancel_pending(self, group: int) -> None:
        """Drop the not-yet-started items of a list (ones already downloading finish)."""
        with self._lock:
            for j in self._jobs.values():
                if j.group == group and j.status == "queued":
                    j.status, j.error = "error", "Skipped"

    def _notify(self, job: Job) -> None:
        if self.on_change:
            self.on_change(job)

    def _run(self, job: Job) -> None:
        if job.status != "queued":  # skipped while waiting
            return

        def progress(p: core.Progress) -> None:
            job.status = p.status
            job.percent = round(p.percent, 1)
            job.speed, job.eta = p.speed, p.eta
            job.title = p.title or job.title
            self._notify(job)

        job.status = "downloading"
        try:
            result = core.download(
                job.url, job.quality, self.output_dir,
                self.cookies_from_browser, self.compatible, progress, subfolder=job.folder,
            )
            job.title = job.title or result.title
            job.files = result.files
            job.status, job.percent = "finished", 100.0
        except Exception as exc:  # noqa: BLE001 - show any failure to the user
            job.status = "error"
            job.error = _clean_error(str(exc), job.platform)
        self._notify(job)


def _clean_error(msg: str, platform: str | None) -> str:
    msg = msg.replace("ERROR: ", "").strip()
    lowered = msg.lower()
    if platform == "instagram" and any(k in lowered for k in ("login", "rate-limit", "cookies", "empty media")):
        msg += "  Tip: Instagram often needs you to be logged in. Restart with --cookies-from-browser chrome (or firefox/edge)."
    return msg
