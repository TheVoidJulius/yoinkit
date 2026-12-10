"""Retake the README screenshots from a running yoinkit.

    yoinkit --ui --no-browser          # in one terminal
    pip install playwright
    python docs/screenshots.py         # in another (uses your installed Edge or Chrome)

It downloads a few real public videos and photos through the app, so it needs a network connection.
"""

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8765/"
OUT = Path(__file__).parent / "screenshots"

VIDEO = "https://www.youtube.com/watch?v=LXb3EKWsInQ"  # 4K nature clip, big enough to catch mid-download
CHANNEL = "https://www.youtube.com/@NASA/shorts"
PHOTOS = "https://x.com/NASA/status/2130037478379663637"


def shoot(page, name: str, full: bool = False) -> None:
    OUT.mkdir(exist_ok=True)
    page.screenshot(path=OUT / f"{name}.png", full_page=full)
    print("saved", OUT / f"{name}.png")


def preview(page, url: str) -> dict:
    page.fill("#url", url)
    page.wait_for_function("document.querySelector('#ftitle').textContent !== 'Looking it up'", timeout=90000)
    page.wait_for_timeout(1500)
    return page.request.post(URL + "api/info", data={"url": url}).json()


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

        page = browser.new_page(viewport={"width": 1120, "height": 720}, device_scale_factor=2)
        page.goto(URL)
        page.request.post(URL + "api/clear", data={})
        page.evaluate("localStorage.clear()")
        page.reload()

        video = preview(page, VIDEO)
        shoot(page, "preview")
        preview(page, CHANNEL)
        shoot(page, "channel")
        page.fill("#url", "")

        page.request.post(URL + "api/download", data={"url": CHANNEL, "quality": "480", "limit": 4})
        photos = page.request.post(URL + "api/info", data={"url": PHOTOS}).json()
        page.request.post(URL + "api/download", data={"url": PHOTOS, "quality": "best",
                                                      "title": photos["title"], "thumbnail": photos["thumbnail"]})
        time.sleep(4)
        page.request.post(URL + "api/download", data={"url": VIDEO, "quality": "1080",
                                                      "title": video["title"], "thumbnail": video["thumbnail"]})

        # Catch the big video partway through, with some list items already saved.
        deadline = time.time() + 600
        while time.time() < deadline:
            jobs = page.request.get(URL + "api/jobs").json()["jobs"]
            big = next(j for j in jobs if j["url"] == VIDEO)
            saved = sum(j["status"] == "finished" for j in jobs if j["group"])
            if big["status"] == "downloading" and 30 <= big["percent"] <= 70 and saved >= 2:
                break
            if big["status"] in ("finished", "error"):
                break
            time.sleep(0.4)
        page.wait_for_timeout(900)
        page.evaluate("document.querySelector('.sheet').scrollIntoView()")
        page.set_viewport_size({"width": 1120, "height": 980})
        page.locator(".sheet").screenshot(path=OUT / "downloads.png")
        print("saved", OUT / "downloads.png")
        browser.close()


if __name__ == "__main__":
    main()
