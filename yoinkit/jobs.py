"""A small background queue that the web UI and clipboard watcher share."""

from __future__ import annotations

import itertools
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

from . import core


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

    def submit(self, url: str, quality: str = "best") -> Job:
        url = url.strip()
        platform = core.detect_platform(url)
        if not platform:
            raise ValueError("That link isn't from YouTube, Instagram, X/Twitter or TikTok.")
        core.format_for(quality)  # validates the preset
        job = Job(next(self._ids), url, quality, platform)
        with self._lock:
            self._jobs[job.id] = job
        self._notify(job)
        self._pool.submit(self._run, job)
        return job

    def list(self) -> list[dict]:
        with self._lock:
            return [j.to_dict() for j in sorted(self._jobs.values(), key=lambda j: -j.id)]

    def clear_done(self) -> None:
        with self._lock:
            self._jobs = {k: j for k, j in self._jobs.items() if j.status not in ("finished", "error")}

    def _notify(self, job: Job) -> None:
        if self.on_change:
            self.on_change(job)

    def _run(self, job: Job) -> None:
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
                self.cookies_from_browser, self.compatible, progress,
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
