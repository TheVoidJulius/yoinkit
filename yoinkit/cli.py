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
    parser.add_argument("urls", nargs="*", help="one or more video links")
    parser.add_argument("-q", "--quality", default="best", choices=core.QUALITIES,
                        help="max resolution, or 'audio' for an MP3 (default: best)")
    parser.add_argument("-o", "--output", default=str(core.DEFAULT_OUTPUT),
                        help="folder to save into (default: %(default)s)")
    parser.add_argument("-w", "--watch", action="store_true",
                        help="watch the clipboard and download every supported link you copy")
    parser.add_argument("--ui", action="store_true", help="open the web UI in your browser")
    parser.add_argument("--port", type=int, default=8765, help="web UI port (default: 8765)")
    parser.add_argument("--no-browser", action="store_true", help="start the web UI without opening a browser tab")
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

    shared = {"output_dir": args.output, "cookies_from_browser": args.cookies_from_browser,
              "compatible": args.compatible}

    if not core.ffmpeg_path():
        print("Warning: ffmpeg not found, so the highest qualities (separate video + audio) can't be merged.")

    if args.watch:
        from .clipboard import watch

        watch(args.quality, shared)
        return 0

    if args.ui or not args.urls:
        from .web import serve

        serve(args.port, open_browser=not args.no_browser, **shared)
        return 0

    failed = 0
    for url in args.urls:
        platform = core.detect_platform(url)
        if not platform:
            print(f"✗ Not a YouTube, Instagram, X or TikTok link: {url}")
            failed += 1
            continue
        print(f"→ [{core.PLATFORM_LABELS[platform]}] {url}")
        try:
            result = core.download(url, args.quality, on_progress=None if args.verbose else _bar,
                                   verbose=args.verbose, **shared)
        except Exception as exc:  # noqa: BLE001
            print(f"\r✗ {str(exc).replace('ERROR: ', '')}".ljust(70))
            failed += 1
            continue
        for f in result.files:
            print(f"\r✓ {f}".ljust(70))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
