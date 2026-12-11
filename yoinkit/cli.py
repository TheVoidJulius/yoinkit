"""Command-line entry point: `yoinkit`."""

from __future__ import annotations

import argparse
import sys

from . import __version__, core

BROWSERS = ("chrome", "firefox", "edge", "brave", "opera", "vivaldi", "chromium", "safari")


def _bar(p: core.Progress) -> None:
    if p.status == "downloading":
        filled = int(p.percent / 4)
        speed = f"{p.speed / 1_048_576:5.1f} MB/s" if p.speed else "         "
        eta = f"ETA {p.eta}s" if p.eta is not None else ""
        sys.stdout.write(f"\r  [{'█' * filled}{'·' * (25 - filled)}] {p.percent:5.1f}%  {speed}  {eta:<10}")
        sys.stdout.flush()
    elif p.status == "processing":
        sys.stdout.write("\r  merging / converting ...".ljust(70))
        sys.stdout.flush()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="yoinkit",
        description="Download videos from YouTube, Instagram, X/Twitter and TikTok in top quality. "
        "Run with no arguments to open the web UI.",
    )
    parser.add_argument("urls", nargs="*", help="video, photo, playlist or channel links")
    parser.add_argument("-q", "--quality", default="best", choices=core.QUALITIES,
                        help="max resolution, or 'audio' for an MP3 (default: best)")
    parser.add_argument("-o", "--output", default=None,
                        help=f"folder to save into (default: the folder you last chose in the app, "
                        f"or {core.DEFAULT_OUTPUT})")
    parser.add_argument("--pick-folder", metavar="START", help=argparse.SUPPRESS)  # used by the app's Change button
    parser.add_argument("-n", "--limit", type=int, metavar="N",
                        help="for playlists, channels and profiles: only the newest N items (default: all; "
                        "25 in clipboard mode)")
    parser.add_argument("-w", "--watch", action="store_true",
                        help="watch the clipboard and download every supported link you copy")
    parser.add_argument("--ui", action="store_true", help="open the web UI in your browser")
    parser.add_argument("--port", type=int, default=8765, help="web UI port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="start the web UI without opening a browser tab")
    parser.add_argument("--no-update-check", action="store_true",
                        help="don't check GitHub once a day for a newer yoinkit")
    parser.add_argument("--no-tray", action="store_true",
                        help="don't show the system tray / menu bar icon; stop with Ctrl+C instead")
    parser.add_argument("--cookies-from-browser", metavar="BROWSER", choices=BROWSERS,
                        help="use your logged-in browser session (needed for private or age-gated posts, "
                        "and often for Instagram)")
    parser.add_argument("--compatible", action="store_true",
                        help="prefer H.264/AAC so files play on any device (slightly larger)")
    parser.add_argument("-v", "--verbose", action="store_true", help="show yt-dlp output")
    parser.add_argument("--version", action="version", version=f"yoinkit {__version__}")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):  # old Windows consoles can't print ✓ or █
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    if args.pick_folder is not None:
        from .settings import pick_folder_dialog

        return pick_folder_dialog(args.pick_folder)
    from . import settings

    output = args.output or settings.saved_output() or core.DEFAULT_OUTPUT
    shared = {"output_dir": str(output), "cookies_from_browser": args.cookies_from_browser,
              "compatible": args.compatible}

    if not core.ffmpeg_path():
        print("Warning: ffmpeg not found, so the highest qualities (separate video + audio) can't be merged.")

    if args.watch:
        from .clipboard import watch

        watch(args.quality, shared, limit=args.limit or 25)
        return 0

    if args.ui or not args.urls:
        from .web import serve

        serve(args.port, open_browser=not args.no_browser, tray=not args.no_tray,
              update_check=not args.no_update_check, **shared)
        return 0

    from . import lists

    failed = 0
    for url in args.urls:
        platform = core.detect_platform(url)
        if not platform:
            print(f"✗ Not a YouTube, Instagram, X or TikTok link: {url}")
            failed += 1
            continue
        label = core.PLATFORM_LABELS[platform]
        if lists.classify(url):
            try:
                listing = lists.read(url, args.limit, args.cookies_from_browser)
            except Exception as exc:  # noqa: BLE001
                print(f"✗ {str(exc).replace('ERROR: ', '')}")
                failed += 1
                continue
            n = len(listing.entries)
            print(f"→ [{label}] {listing.title}: {n} item{'s' if n != 1 else ''}")
            items = [(e["url"], f"  [{i}/{n}] ", listing.title) for i, e in enumerate(listing.entries, 1)]
        else:
            print(f"→ [{label}] {url}")
            items = [(url, "", None)]
        for item_url, prefix, folder in items:
            if prefix:
                print(f"{prefix}{item_url}")
            try:
                result = core.download(item_url, args.quality, on_progress=None if args.verbose else _bar,
                                       verbose=args.verbose, subfolder=folder, **shared)
            except Exception as exc:  # noqa: BLE001
                print(f"\r✗ {str(exc).replace('ERROR: ', '')}".ljust(70))
                failed += 1
                continue
            for f in result.files:
                print(f"\r✓ {f}".ljust(70))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
