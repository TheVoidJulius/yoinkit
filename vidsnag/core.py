"""Core download logic: platform detection, quality presets and the yt-dlp call."""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse

import yt_dlp

# Hosts per platform. A URL matches when its host is one of these or a subdomain of one.
PLATFORMS: dict[str, tuple[str, ...]] = {
    "youtube": ("youtube.com", "youtu.be", "youtube-nocookie.com"),
    "instagram": ("instagram.com", "instagr.am"),
    "twitter": ("twitter.com", "x.com", "t.co"),
    "tiktok": ("tiktok.com",),
}

PLATFORM_LABELS = {
    "youtube": "YouTube",
    "instagram": "Instagram",
    "twitter": "X / Twitter",
    "tiktok": "TikTok",
}

# Quality presets. Video presets cap the height; "best" takes whatever is highest.
QUALITIES = ("best", "2160", "1440", "1080", "720", "480", "audio")

DEFAULT_OUTPUT = Path.home() / "Downloads" / "vidsnag"

_URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)


def detect_platform(url: str) -> str | None:
    """Return the platform key for a URL, or None if it is not supported."""
    try:
        host = (urlparse(url.strip()).hostname or "").lower()
    except ValueError:
        return None
    for platform, hosts in PLATFORMS.items():
        if any(host == h or host.endswith("." + h) for h in hosts):
            return platform
    return None


def find_url(text: str) -> str | None:
    """Pull the first supported URL out of arbitrary text (e.g. the clipboard)."""
    for match in _URL_RE.finditer(text or ""):
        url = match.group(0).rstrip(").,;!?]")
        if detect_platform(url):
            return url
    return None


def format_for(quality: str, compatible: bool = False) -> tuple[str, list[str]]:
    """Return (format selector, format sort) for a quality preset."""
    if quality not in QUALITIES:
        raise ValueError(f"Unknown quality {quality!r}. Choose from: {', '.join(QUALITIES)}")
    if quality == "audio":
        return "bestaudio/best", []
    sort = ["res", "fps"]
    if compatible:
        # H.264 + AAC plays everywhere (old TVs, Windows Photos, WhatsApp), at some cost in size.
        sort += ["vcodec:h264", "acodec:aac"]
    if quality == "best":
        return "bestvideo*+bestaudio/best", sort
    h = int(quality)
    return f"bestvideo*[height<={h}]+bestaudio/best[height<={h}]/bestvideo*+bestaudio/best", sort


def ffmpeg_path() -> str | None:
    """System ffmpeg if installed, otherwise the binary bundled by imageio-ffmpeg."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


@dataclass
class Progress:
    status: str  # "downloading", "processing", "finished", "error"
    percent: float = 0.0
    speed: float | None = None  # bytes/second
    eta: int | None = None  # seconds
    filename: str | None = None
    title: str | None = None


@dataclass
class Result:
    url: str
    platform: str | None
    title: str
    files: list[str] = field(default_factory=list)


class _QuietLogger:
    def __init__(self, verbose: bool = False):
        self.verbose = verbose

    def debug(self, msg: str) -> None:
        if self.verbose and not msg.startswith("[debug] "):
            print(msg)

    def info(self, msg: str) -> None:
        if self.verbose:
            print(msg)

    def warning(self, msg: str) -> None:
        if self.verbose:
            print(msg)

    def error(self, msg: str) -> None:
        pass  # surfaced through the raised DownloadError instead


def build_options(
    quality: str = "best",
    output_dir: str | Path = DEFAULT_OUTPUT,
    cookies_from_browser: str | None = None,
    compatible: bool = False,
    on_progress: Callable[[Progress], None] | None = None,
    verbose: bool = False,
) -> dict:
    fmt, sort = format_for(quality, compatible)
    out = Path(output_dir).expanduser()
    opts: dict = {
        "format": fmt,
        "format_sort": sort,
        "outtmpl": str(out / "%(extractor_key)s" / "%(title).90B [%(id)s].%(ext)s"),
        "windowsfilenames": True,
        "noplaylist": True,
        "logger": _QuietLogger(verbose),
        "noprogress": True,
        "retries": 5,
        "fragment_retries": 5,
        "concurrent_fragment_downloads": 4,
    }
    ff = ffmpeg_path()
    if ff:
        opts["ffmpeg_location"] = ff
    if quality == "audio":
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "0"},
        ]
    else:
        opts["merge_output_format"] = "mp4"
    if cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser,)
    if on_progress:
        opts["progress_hooks"] = [_progress_hook(on_progress)]
        opts["postprocessor_hooks"] = [_postprocess_hook(on_progress)]
    return opts


def _progress_hook(cb: Callable[[Progress], None]):
    def hook(d: dict) -> None:
        title = (d.get("info_dict") or {}).get("title")
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            cb(Progress("downloading", 100.0 * done / total if total else 0.0,
                        d.get("speed"), d.get("eta"), d.get("filename"), title))
        elif d["status"] == "finished":
            cb(Progress("processing", 100.0, filename=d.get("filename"), title=title))

    return hook


def _postprocess_hook(cb: Callable[[Progress], None]):
    def hook(d: dict) -> None:
        if d["status"] == "started":
            cb(Progress("processing", 100.0))

    return hook


def fetch_info(url: str, cookies_from_browser: str | None = None) -> dict:
    """Metadata only (title, thumbnail, duration, uploader) without downloading."""
    opts = {"logger": _QuietLogger(), "noplaylist": True, "skip_download": True}
    if cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser,)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    if info.get("_type") == "playlist" and info.get("entries"):
        first = next((e for e in info["entries"] if e), {})
        info = {**first, "title": info.get("title") or first.get("title"), "count": len(info["entries"])}
    heights = sorted({f.get("height") for f in info.get("formats") or [] if f.get("height")})
    return {
        "title": info.get("title") or info.get("description") or url,
        "uploader": info.get("uploader") or info.get("channel"),
        "thumbnail": info.get("thumbnail"),
        "duration": info.get("duration"),
        "max_height": heights[-1] if heights else None,
        "count": info.get("count", 1),
    }


def download(
    url: str,
    quality: str = "best",
    output_dir: str | Path = DEFAULT_OUTPUT,
    cookies_from_browser: str | None = None,
    compatible: bool = False,
    on_progress: Callable[[Progress], None] | None = None,
    verbose: bool = False,
) -> Result:
    """Download one URL. Raises yt_dlp.utils.DownloadError on failure."""
    opts = build_options(quality, output_dir, cookies_from_browser, compatible, on_progress, verbose)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
    entries = info.get("entries") if info.get("_type") == "playlist" else [info]
    files = [
        rd["filepath"]
        for e in entries or []
        if e
        for rd in e.get("requested_downloads") or []
        if rd.get("filepath")
    ]
    if on_progress:
        on_progress(Progress("finished", 100.0, filename=files[0] if files else None))
    return Result(url, detect_platform(url), info.get("title") or url, files)
