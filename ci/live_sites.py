"""Download real posts from every site and report what works. Run weekly by CI (live-sites.yml).

YouTube video downloads are skipped: YouTube bot-checks GitHub's servers. Everything else is real.
Prints a table and exits non-zero if a check marked `must` fails.
"""

import sys
import tempfile
import traceback
from pathlib import Path

from yoinkit import core, lists

TIKTOK_ACCOUNTS = ["nasa", "natgeo", "bbcnews"]
# Accounts that often post photo slideshows (carousels); checked post by post.
SLIDESHOW_ACCOUNTS = ["natgeo", "nasa", "bbcnews", "theeconomist", "washingtonpost", "voguemagazine"]


def tiktok_entries():
    for name in TIKTOK_ACCOUNTS:
        try:
            listing = lists.read(f"https://www.tiktok.com/@{name}", 30)
            if listing.entries:
                return name, listing.entries
        except Exception as exc:  # noqa: BLE001
            print(f"  (tiktok @{name}: {str(exc)[:120]})")
    return None, []


def find_slideshow():
    """Ask TikTok about each recent post until one turns out to be a photo slideshow."""
    import yt_dlp

    from yoinkit import photos

    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
        for name in SLIDESHOW_ACCOUNTS:
            try:
                entries = lists.read(f"https://www.tiktok.com/@{name}", 25).entries
            except Exception:  # noqa: BLE001
                continue
            for e in entries:
                try:
                    post = photos.tiktok_post(ydl, e["url"])
                except Exception:  # noqa: BLE001
                    continue
                if post.photos:
                    print(f"  slideshow found: {e['url']} ({len(post.photos)} photos)")
                    return [e["url"]]
    return []


def main() -> int:
    out = Path(tempfile.mkdtemp())
    results = []

    def check(name, fn, must=True):
        try:
            detail = fn()
            results.append((name, "ok", detail, must))
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            results.append((name, "FAIL", str(exc).replace("ERROR: ", "")[:160], must))

    def files(url, **kw):
        r = core.download(url, "480", out, **kw)
        assert r.files, "no files"
        names = sorted({Path(f).suffix for f in r.files})
        return f"{len(r.files)} file(s) {','.join(names)}: {Path(r.files[0]).stem[:50]}"

    check("X photos (7)", lambda: files("https://x.com/NASA/status/2130037478379663637"))
    check("Instagram carousel", lambda: files("https://www.instagram.com/p/DgK2g97F9vn/"), must=False)
    check("YouTube channel listing", lambda: f"{lists.read('https://www.youtube.com/@NASA/shorts', 5).count} items")

    account, entries = tiktok_entries()
    check("TikTok profile listing", lambda: f"@{account}: {len(entries)} items" if entries else (_ for _ in ()).throw(
        RuntimeError("no TikTok profile could be listed")), must=False)
    videos = [e["url"] for e in entries if "/video/" in e["url"]]
    slides = [e["url"] for e in entries if "/photo/" in e["url"]] or find_slideshow()
    print("TikTok sample:", [e["url"] for e in entries[:5]])
    videos = [v for v in videos if v not in slides]
    if videos:
        check("TikTok video", lambda: files(videos[0]), must=False)
    if slides:
        def slideshow():
            detail = files(slides[0])
            assert not detail.startswith("1 file"), f"expected every photo, got {detail}"
            return detail
        check("TikTok photo slideshow", slideshow, must=False)
    else:
        results.append(("TikTok photo slideshow", "skip", "no slideshow among the sampled posts", False))

    print("\n| Check | Result | Detail |\n|---|---|---|")
    for name, res, detail, _ in results:
        print(f"| {name} | {res} | {detail} |")
    return 1 if any(res == "FAIL" and must for _, res, _, must in results) else 0


if __name__ == "__main__":
    sys.exit(main())
