"""Watch the clipboard: copy a supported link anywhere and it downloads by itself."""

from __future__ import annotations

import time

from . import core
from .jobs import Job, JobManager


def _reader():
    """Return a function that reads clipboard text, using tkinter (ships with Python)."""
    import tkinter

    root = tkinter.Tk()
    root.withdraw()

    def read() -> str:
        try:
            root.update()
            return root.clipboard_get()
        except tkinter.TclError:  # clipboard empty or holds an image
            return ""

    return read


def _print_change(job: Job) -> None:
    label = core.PLATFORM_LABELS.get(job.platform or "", "?")
    name = job.title or job.url
    if job.kind == "list":
        if job.status == "queued":
            print(f"  + [{label}] list    {job.title}: {job.total} items queued")
        elif job.status == "error":
            print(f"  ✗ [{label}] failed  {job.url}\n      {job.error}")
        return
    if job.status == "queued" and job.group is None:
        print(f"  + [{label}] queued  {job.url}")
    elif job.status == "finished":
        if len(job.files) > 1:
            print(f"  ✓ [{label}] saved   {len(job.files)} files from {name}")
        else:
            print(f"  ✓ [{label}] saved   {job.files[0] if job.files else name}")
    elif job.status == "error":
        print(f"  ✗ [{label}] failed  {name}\n      {job.error}")


def watch(quality: str, manager_kwargs: dict, interval: float = 0.8, limit: int | None = 25) -> None:
    try:
        read = _reader()
    except Exception as exc:  # no display, or tkinter missing
        raise SystemExit(f"Can't read the clipboard here ({exc}). Use the CLI or the web UI instead.")

    manager = JobManager(on_change=_print_change, **manager_kwargs)
    print(f"Watching the clipboard. Copy a YouTube, Instagram, X or TikTok link to download it ({quality}).")
    print(f"Saving to {manager.output_dir}. Press Ctrl+C to stop.\n")

    last = core.find_url(read())  # don't grab whatever was already copied
    seen: set[str] = set()
    try:
        while True:
            url = core.find_url(read())
            if url and url != last and url not in seen:
                seen.add(url)
                manager.submit(url, quality, limit=limit)
            last = url or last
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped watching.")
