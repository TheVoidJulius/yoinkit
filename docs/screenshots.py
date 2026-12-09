"""Retake the README screenshots from a running yoinkit.

    yoinkit --ui --no-browser          # in one terminal
    pip install playwright
    python docs/screenshots.py         # in another (uses your installed Edge or Chrome)

It downloads a few real public videos through the UI, so it needs a network connection.
"""

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/"
OUT = Path(__file__).parent / "screenshots"

PREVIEW = "https://www.youtube.com/watch?v=LXb3EKWsInQ"  # 4K nature clip
QUEUE = [
    ("https://www.instagram.com/reel/Chunk8-jurw/", "best"),
    ("https://twitter.com/BrooklynNets/status/1349794411333394432", "best"),
    ("https://youtu.be/jNQXAC9IVRw", "audio"),
    (PREVIEW, "1080"),  # big enough to still be downloading for the shot
]


def shoot(page, name: str) -> None:
    OUT.mkdir(exist_ok=True)
    page.locator("main").screenshot(path=OUT / f"{name}.png")
    print("saved", OUT / f"{name}.png")


def main() -> None:
    with sync_playwright() as p:
        for channel in ("msedge", "chrome", None):
            try:
                browser = p.chromium.launch(channel=channel) if channel else p.chromium.launch()
                break
            except Exception:
                continue
        else:
            sys.exit("No Edge/Chrome found. Run: playwright install chromium")

        page = browser.new_page(viewport={"width": 1000, "height": 900}, device_scale_factor=2,
                                color_scheme="dark")
        page.goto(URL)
        page.request.post(URL + "api/clear", data={})
        page.evaluate("localStorage.clear()")
        page.reload()
        page.wait_for_timeout(800)
        


        page.fill("#url", PREVIEW)
        page.wait_for_function("!document.querySelector('#ptitle').textContent.startsWith('Looking')", timeout=60000)
        page.wait_for_function("document.querySelector('#thumb').complete", timeout=30000)
        page.get_by_role("button", name="1080p").click()
        page.wait_for_timeout(500)
        shoot(page, "preview")

        page.fill("#url", "")
        for url, quality in QUEUE:
            page.request.post(URL + "api/download", data={"url": url, "quality": quality})
            time.sleep(0.3)

        # Wait until the small ones are done and the big one is partway through.
        deadline = time.time() + 600
        while time.time() < deadline:
            jobs = page.request.get(URL + "api/jobs").json()["jobs"]
            big = next(j for j in jobs if j["url"] == PREVIEW)
            done = sum(j["status"] == "finished" for j in jobs if j is not big)
            if done == len(QUEUE) - 1 and big["status"] == "downloading" and 20 <= big["percent"] <= 75:
                break
            if big["status"] in ("finished", "error"):
                break
            time.sleep(0.5)
        page.wait_for_timeout(800)
        shoot(page, "downloads")
        browser.close()


if __name__ == "__main__":
    main()
