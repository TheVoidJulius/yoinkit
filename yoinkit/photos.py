"""Photos and carousels for Instagram, X/Twitter and TikTok.

yt-dlp only saves videos. It does read the photos of a post, though, so we reuse its
(logged-out) site access to find them and download the full-size files ourselves.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import urlparse

from yt_dlp.networking import Request
from yt_dlp.utils import sanitize_filename, traverse_obj

_EXT = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/heic": "heic", "image/gif": "gif"}


@dataclass
class Post:
    """What a post contains: photo URLs (full size), how many videos, and a title for files."""

    id: str
    title: str
    photos: list[str] = field(default_factory=list)
    videos: int = 0
    thumbnail: str | None = None


def _title(author: str | None, text: str | None, fallback: str) -> str:
    text = re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", text or "")).strip()
    if len(text) > 70:
        text = text[:70].rsplit(" ", 1)[0] + "…"
    return " - ".join(x for x in (author, text) if x) or fallback


# --- Instagram -----------------------------------------------------------------------------

def instagram_post(info: dict) -> Post:
    """Build a Post from yt-dlp's (download=False) result for an Instagram post."""
    entries = info.get("entries") if info.get("_type") == "playlist" else [info]
    entries = [e for e in entries or [] if e]
    photos = [e["thumbnail"] for e in entries if not e.get("formats") and e.get("thumbnail")]
    videos = sum(1 for e in entries if e.get("formats"))
    author = info.get("channel") or info.get("uploader") or (entries[0].get("channel") if entries else None)
    text = info.get("description") or (entries[0].get("description") if entries else None)
    return Post(
        id=str(info.get("display_id") or info.get("id")),
        title=_title(author, text, f"Instagram post {info.get('id')}"),
        photos=photos,
        videos=videos,
        thumbnail=(photos[0] if photos else entries[0].get("thumbnail") if entries else None),
    )


# --- X / Twitter ---------------------------------------------------------------------------

_TWEET_ID = re.compile(r"/status(?:es)?/(\d+)")


def twitter_post(ydl, url: str) -> Post | None:
    match = _TWEET_ID.search(url)
    if not match:
        return None
    twid = match.group(1)
    ie = ydl.get_info_extractor("Twitter")
    ie.initialize()
    status = ie._extract_status(twid)  # same guest-token API yt-dlp uses for videos
    media = traverse_obj(status, ("extended_entities", "media", ..., {dict})) or []
    photos = []
    for m in media:
        if m.get("type") == "photo" and m.get("media_url_https"):
            base, _, ext = m["media_url_https"].rpartition(".")
            photos.append(f"{base}?format={ext}&name=orig")  # original resolution
    videos = sum(1 for m in media if m.get("type") in ("video", "animated_gif"))
    author = traverse_obj(status, ("user", "name"))
    return Post(
        id=twid,
        title=_title(author, status.get("full_text") or status.get("text"), f"Post {twid}"),
        photos=photos,
        videos=videos,
        thumbnail=(media[0].get("media_url_https") if media else None),
    )


# --- TikTok photo posts --------------------------------------------------------------------

def tiktok_resolve(ydl, url: str) -> str:
    """Short links (vm.tiktok.com/…) hide whether a post is a video or a photo slideshow."""
    host = (urlparse(url).hostname or "").lower()
    if host.startswith(("vm.", "vt.")) or "/t/" in urlparse(url).path:
        try:
            with ydl.urlopen(Request(url, method="HEAD")) as resp:
                return resp.url
        except Exception:
            return url
    return url


def is_tiktok_photo(url: str) -> bool:
    return "/photo/" in urlparse(url).path


def tiktok_post(ydl, url: str) -> Post:
    post_id = urlparse(url).path.rstrip("/").rsplit("/", 1)[-1]
    ie = ydl.get_info_extractor("TikTok")
    ie.initialize()
    data, status = ie._extract_web_data_and_status(url, post_id)
    if not data or status not in (0, None):
        raise RuntimeError(f"TikTok didn't return this post (status {status}). It may be private or removed.")
    photos = traverse_obj(data, ("imagePost", "images", ..., "imageURL", "urlList", 0, {str})) or []
    author = traverse_obj(data, ("author", "uniqueId"))
    return Post(
        id=post_id,
        title=_title(author, data.get("desc"), f"TikTok {post_id}"),
        photos=photos,
        thumbnail=photos[0] if photos else None,
    )


# --- Saving --------------------------------------------------------------------------------

def save(
    ydl,
    post: Post,
    folder: Path,
    referer: str,
    on_step: Callable[[int, int], None] | None = None,
) -> list[str]:
    """Download every photo of a post. Returns the saved file paths."""
    folder.mkdir(parents=True, exist_ok=True)
    base = sanitize_filename(f"{post.title} [{post.id}]")[:150]
    files = []
    total = len(post.photos)
    for i, photo_url in enumerate(post.photos, 1):
        req = Request(photo_url, headers={"Referer": referer})
        with ydl.urlopen(req) as resp:
            ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            ext = _EXT.get(ctype) or Path(urlparse(photo_url).path).suffix.lstrip(".") or "jpg"
            name = f"{base}.{ext}" if total == 1 else f"{base} {i:02d}.{ext}"
            path = folder / name
            with open(path, "wb") as fh:
                while chunk := resp.read(1 << 16):
                    fh.write(chunk)
        files.append(str(path))
        if on_step:
            on_step(i, total)
    return files
