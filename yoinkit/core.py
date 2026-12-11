"""Core download logic: platform detection, quality presets and the yt-dlp call."""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse

import yt_dlp

from . import photos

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

DEFAULT_OUTPUT = Path.home() / "Downloads" / "yoinkit"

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
    subfolder: str | None = None,
) -> dict:
    fmt, sort = format_for(quality, compatible)
    out = Path(output_dir).expanduser()
    sub = safe_folder(subfolder).replace("%", "%%") if subfolder else None
    opts: dict = {
        "format": fmt,
        "format_sort": sort,
        "outtmpl": str(out / "%(extractor_key)s" / (sub or "") / "%(title).90B [%(id)s].%(ext)s"),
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


PHOTO_SITES = ("instagram", "twitter", "tiktok")
_SITE_FOLDER = {"instagram": "Instagram", "twitter": "Twitter", "tiktok": "TikTok"}


def _summary(title, uploader, thumbnail, *, duration=None, max_height=None, photos=0, videos=1) -> dict:
    return {
        "title": title, "uploader": uploader, "thumbnail": thumbnail, "duration": duration,
        "max_height": max_height, "photos": photos, "videos": videos, "count": photos + videos, "kind": "post",
    }


def safe_folder(name: str) -> str:
    """A folder name that is valid on Windows, macOS and Linux."""
    from yt_dlp.utils import sanitize_filename

    return (sanitize_filename(name.strip()) or "list")[:80].rstrip(". ")


def fetch_info(url: str, cookies_from_browser: str | None = None) -> dict:
    """Metadata only (title, thumbnail, length, best height, photo/video counts) without downloading.

    Playlist, channel and profile links return {"kind": "list", …} with the first items instead.
    """
    from . import lists

    if lists.classify(url):
        listing = lists.read(url, lists.PREVIEW_LIMIT, cookies_from_browser)
        return {
            "kind": "list", "list_kind": listing.kind, "title": listing.title, "uploader": listing.uploader,
            "thumbnail": listing.thumbnail, "count": listing.count, "more": listing.more,
            "items": listing.entries[:8], "list_url": listing.url,
        }
    info = _fetch_one(url, cookies_from_browser)
    pl = lists.playlist_of(url)
    if pl:
        try:
            listing = lists.read(pl, 1, cookies_from_browser)
            info["playlist"] = {"url": listing.url, "title": listing.title, "count": listing.count}
        except Exception:
            pass
    return info


def _fetch_one(url: str, cookies_from_browser: str | None = None) -> dict:
    opts = {"logger": _QuietLogger(), "noplaylist": True, "skip_download": True, "ignore_no_formats_error": True}
    if cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser,)
    platform = detect_platform(url)
    with yt_dlp.YoutubeDL(opts) as ydl:
        if platform == "tiktok":
            url = photos.tiktok_resolve(ydl, url)
            post = photos.tiktok_post(ydl, url) if photos.is_tiktok_photo(url) else _try(photos.tiktok_post, ydl, url)
            if post and post.photos:
                return _summary(post.title, None, post.thumbnail, photos=len(post.photos), videos=0)
        if platform == "twitter":
            post = _try(photos.twitter_post, ydl, url)
            if post and post.photos and not post.videos:
                return _summary(post.title, None, post.thumbnail, photos=len(post.photos), videos=0)
        info = ydl.extract_info(url, download=False)

    if platform == "instagram":
        post = photos.instagram_post(info)
        if post.photos:
            return _summary(post.title, info.get("channel"), post.thumbnail,
                            photos=len(post.photos), videos=post.videos)

    entries = [e for e in (info.get("entries") or []) if e] if info.get("_type") == "playlist" else [info]
    first = entries[0] if entries else info
    heights = sorted({f.get("height") for e in entries for f in e.get("formats") or [] if f.get("height")})
    n_photos = len(post.photos) if platform == "twitter" and post else 0
    return _summary(
        info.get("title") or first.get("title") or url,
        first.get("uploader") or first.get("channel"),
        first.get("thumbnail") or info.get("thumbnail"),
        duration=first.get("duration"),
        max_height=heights[-1] if heights else None,
        photos=n_photos,
        videos=max(len(entries), 1),
    )


def _try(fn, *args):
    try:
        return fn(*args)
    except Exception:
        return None


def _video_files(info: dict | None) -> list[str]:
    if not info:
        return []
    entries = info.get("entries") if info.get("_type") == "playlist" else [info]
    return [
        rd["filepath"]
        for e in entries or []
        if e
        for rd in e.get("requested_downloads") or []
        if rd.get("filepath")
    ]


def download(
    url: str,
    quality: str = "best",
    output_dir: str | Path = DEFAULT_OUTPUT,
    cookies_from_browser: str | None = None,
    compatible: bool = False,
    on_progress: Callable[[Progress], None] | None = None,
    verbose: bool = False,
    subfolder: str | None = None,
) -> Result:
    """Download everything in one post: videos at the chosen quality, plus any photos.

    Raises yt_dlp.utils.DownloadError (or another exception) on failure.
    """
    platform = detect_platform(url)
    opts = build_options(quality, output_dir, cookies_from_browser, compatible, on_progress, verbose, subfolder)
    folder = Path(output_dir).expanduser() / _SITE_FOLDER.get(platform or "", "Other")
    if subfolder:
        folder /= safe_folder(subfolder)
    files: list[str] = []
    title = url

    def photo_progress(post):
        def step(i: int, total: int) -> None:
            if on_progress:
                on_progress(Progress("downloading", 100.0 * i / total, title=post.title))
        return step

    def save_photos(ydl, post) -> None:
        if on_progress:
            on_progress(Progress("downloading", 0.0, title=post.title))
        files.extend(photos.save(ydl, post, folder, referer=url, on_step=photo_progress(post)))

    with yt_dlp.YoutubeDL(opts) as ydl:
        if quality == "audio" or platform not in PHOTO_SITES:
            info = ydl.extract_info(url, download=True)
            files, title = _video_files(info), info.get("title") or url

        elif platform == "tiktok":
            url = photos.tiktok_resolve(ydl, url)
            if photos.is_tiktok_photo(url):
                post = photos.tiktok_post(ydl, url)
                if not post.photos:
                    raise RuntimeError("This TikTok photo post has no images that can be downloaded.")
                save_photos(ydl, post)
                title = post.title
            else:
                try:
                    info = ydl.extract_info(url, download=True)
                    files, title = _video_files(info), info.get("title") or url
                except yt_dlp.utils.DownloadError:
                    # Slideshows are sometimes linked as /video/: fall back to their photos.
                    post = _try(photos.tiktok_post, ydl, url)
                    if not (post and post.photos):
                        raise
                    save_photos(ydl, post)
                    title = post.title

        elif platform == "twitter":
            post = _try(photos.twitter_post, ydl, url)
            if post and post.photos:
                save_photos(ydl, post)
                title = post.title
            # Photo-only posts skip yt-dlp: it would follow a link in the text instead.
            if not post or post.videos or not post.photos:
                info = ydl.extract_info(url, download=True)
                files += _video_files(info)
                title = (post.title if post and post.photos else None) or info.get("title") or url

        else:  # instagram
            try:
                info = ydl.extract_info(url, download=True)  # pure video posts: one request, as before
                files, title = _video_files(info), info.get("title") or url
            except yt_dlp.utils.DownloadError as exc:
                if "no video" not in str(exc).lower():
                    raise
                # The post has photos (maybe mixed with videos): read it again without failing on them.
                ydl.params["ignore_no_formats_error"] = True
                info = ydl.extract_info(url, download=False)
                post = photos.instagram_post(info)
                save_photos(ydl, post)
                title = post.title
                entries = info.get("entries") if info.get("_type") == "playlist" else [info]
                for entry in entries or []:
                    if entry and entry.get("formats"):
                        files += _video_files(ydl.process_ie_result(entry, download=True))

    if not files:
        raise RuntimeError("Nothing was downloaded. The post may be private, removed, or have no media.")
    if on_progress:
        on_progress(Progress("finished", 100.0, filename=files[0], title=title))
    return Result(url, platform, title, files)
