"""Playlists, channels and profiles: links that stand for many posts at once."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import parse_qs, urlparse

import yt_dlp

from . import core

_YT_CHANNEL = re.compile(r"^/(@[^/]+|channel/[^/]+|c/[^/]+|user/[^/]+)(?:/(videos|shorts|streams|featured))?/?$")
_TIKTOK_USER = re.compile(r"^/@([\w.-]+)/?$")
_IG_PROFILE = re.compile(r"^/([A-Za-z0-9._]+)/?(?:reels/?|tagged/?)?$")
_IG_RESERVED = {"p", "reel", "reels", "tv", "stories", "explore", "accounts", "direct", "about", "legal"}
_X_PROFILE = re.compile(r"^/([A-Za-z0-9_]{1,15})(?:/(?:media|with_replies|highlights))?/?$")
_X_RESERVED = {"i", "home", "explore", "search", "settings", "messages", "notifications", "compose", "login", "tos", "privacy"}

PREVIEW_LIMIT = 60  # entries read for the preview; enough to show "60+" for big channels


class Unsupported(ValueError):
    """A list link yoinkit can't download (e.g. needs a login the site won't give)."""


@dataclass
class Listing:
    url: str
    kind: str  # "playlist", "channel" or "profile"
    title: str
    uploader: str | None = None
    count: int | None = None  # total if the site says; otherwise how many were read
    more: bool = False  # True when there are more items than were read
    thumbnail: str | None = None
    entries: list[dict] = field(default_factory=list)  # {"url", "title", "thumbnail", "duration"}


def classify(url: str) -> tuple[str, str] | None:
    """Return (kind, normalized URL) if the link is a playlist/channel/profile, else None."""
    platform = core.detect_platform(url)
    parsed = urlparse(url.strip())
    path = parsed.path or "/"
    if platform == "youtube":
        query = parse_qs(parsed.query)
        if path.startswith("/playlist") and query.get("list"):
            return "playlist", f"https://www.youtube.com/playlist?list={query['list'][0]}"
        m = _YT_CHANNEL.match(path)
        if m:
            tab = m.group(2) if m.group(2) in ("videos", "shorts", "streams") else "videos"
            return "channel", f"https://www.youtube.com/{m.group(1)}/{tab}"
    elif platform == "tiktok":
        m = _TIKTOK_USER.match(path)
        if m:
            return "profile", f"https://www.tiktok.com/@{m.group(1)}"
    elif platform == "instagram":
        m = _IG_PROFILE.match(path)
        if m and m.group(1).lower() not in _IG_RESERVED:
            return "profile", f"https://www.instagram.com/{m.group(1)}/"
    elif platform == "twitter":
        m = _X_PROFILE.match(path)
        if m and m.group(1).lower() not in _X_RESERVED:
            return "profile", f"https://x.com/{m.group(1)}"
    return None


def playlist_of(url: str) -> str | None:
    """For a YouTube video opened from a playlist (watch?v=…&list=…), the playlist's URL."""
    if core.detect_platform(url) != "youtube":
        return None
    parsed = urlparse(url)
    ids = parse_qs(parsed.query).get("list")
    # Mixes and "watch later" aren't real playlists you can list without an account.
    if parsed.path.startswith("/watch") and ids and not ids[0].startswith(("RD", "WL", "LL")):
        return f"https://www.youtube.com/playlist?list={ids[0]}"
    return None


def _best_thumb(entry: dict) -> str | None:
    thumbs = [t for t in entry.get("thumbnails") or [] if t.get("url")]
    if thumbs:
        return max(thumbs, key=lambda t: (t.get("width") or 0) * (t.get("height") or 0))["url"]
    return entry.get("thumbnail")


def _entry_url(entry: dict, platform: str | None) -> str | None:
    url = entry.get("webpage_url") or entry.get("url")
    if url and url.startswith("http"):
        return url
    if platform == "youtube" and entry.get("id"):
        return f"https://www.youtube.com/watch?v={entry['id']}"
    return None


def read(url: str, limit: int | None = None, cookies_from_browser: str | None = None) -> Listing:
    """List the items behind a playlist/channel/profile link (newest first for channels)."""
    found = classify(url) or (("playlist", playlist_of(url)) if playlist_of(url) else None)
    if not found:
        raise ValueError("That link isn't a playlist, channel or profile.")
    kind, url = found
    platform = core.detect_platform(url)
    if platform == "twitter":
        raise Unsupported("X/Twitter doesn't show profiles to logged-out apps, so yoinkit can't download a "
                          "whole X profile. Paste the links of the posts you want instead.")
    if platform == "instagram" and not cookies_from_browser:
        raise Unsupported("Instagram only shows profiles to logged-in users. Restart yoinkit with "
                          "--cookies-from-browser chrome (or firefox, edge…) to try, or paste single post links.")

    opts = {"logger": core._QuietLogger(), "extract_flat": "in_playlist", "skip_download": True}
    if limit:
        opts["playlistend"] = limit
    if cookies_from_browser:
        opts["cookiesfrombrowser"] = (cookies_from_browser,)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

    entries = []
    for e in info.get("entries") or []:
        if not e:
            continue
        link = _entry_url(e, platform)
        if link:
            entries.append({"url": link, "title": e.get("title"), "thumbnail": _best_thumb(e),
                            "duration": e.get("duration")})
    total = info.get("playlist_count")
    if not entries:
        raise ValueError("Couldn't find any videos there. The list may be private, empty or region-locked.")
    more = bool(limit and len(entries) >= limit and (total is None or total > len(entries)))
    title = info.get("title") or info.get("uploader") or url
    if kind == "channel":
        title = re.sub(r"\s+-\s+(Videos|Shorts|Live)$", "", title)
    return Listing(
        url=url, kind=kind, title=title,
        uploader=info.get("uploader") or info.get("channel"),
        count=total or len(entries), more=more and total is None,
        thumbnail=_best_thumb(info) or entries[0]["thumbnail"],
        entries=entries,
    )
