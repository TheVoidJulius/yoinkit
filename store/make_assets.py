"""Make the store screenshots (1280x800) and promo tile (440x280) from the real popup.

    yoinkit --ui --no-browser          # in one terminal
    pip install playwright
    python store/make_assets.py        # needs Edge or Chrome installed
"""

import base64
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
EXT = ROOT.parent / "extension"
SHOTS = [
    ("1-channel", "https://www.youtube.com/@NASA/shorts", "A whole channel, newest first.",
     "Click the yoinkit button on a channel or playlist and pick how many videos to grab."),
    ("2-photos", "https://x.com/NASA/status/2130037478379663637", "Every photo, full size.",
     "Photo posts and carousels from Instagram and X save at the biggest size the site has."),
    ("3-video", "https://www.youtube.com/watch?v=LXb3EKWsInQ", "Up to 4K, one click.",
     "Pick the quality, click Yoink it, and the yoinkit app on your computer downloads it."),
]

FRAME = """<!DOCTYPE html><meta charset=utf-8><style>
body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;font-family:Bahnschrift,'DIN Alternate',Roboto,sans-serif;
 background:radial-gradient(ellipse 70% 60% at 35% 35%,#f8fbfb,#e6ecee 75%);color:#1f2a30;display:flex;align-items:center}}
.text{{flex:1;padding-left:{pad}px}} h1{{font:700 {big}px/0.95 'Bahnschrift Condensed','Arial Narrow',sans-serif;letter-spacing:-.03em;margin:0 0 {gap}px}}
p{{font-size:{small}px;line-height:1.4;color:#5f6e76;margin:0;max-width:16em}}
.word{{font:700 {wsize}px/1 'Bahnschrift Condensed','Arial Narrow',sans-serif;letter-spacing:-.03em;margin-bottom:{gap}px}}
.pop{{margin-right:{pad}px;border-radius:10px;box-shadow:0 30px 60px -20px rgba(31,42,48,.35),0 0 0 1px #cfd8dc;width:{popw}px;display:block}}
</style><div class=text>{word}<h1>{title}</h1><p>{body}</p></div>{img}"""


def popup_png(ctx, ext_id: str, url: str) -> bytes:
    pg = ctx.new_page()
    pg.set_viewport_size({"width": 340, "height": 560})
    pg.goto(f"chrome-extension://{ext_id}/popup.html?url={url}")
    for _ in range(240):
        if pg.inner_text("#note") != "Looking it up":
            break
        time.sleep(0.25)
    time.sleep(1.5)
    h = pg.evaluate("document.querySelector('main').getBoundingClientRect().bottom") + 4
    png = pg.screenshot(clip={"x": 0, "y": 0, "width": 340, "height": h})
    pg.close()
    return png


def main() -> None:
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            tempfile.mkdtemp(), channel="msedge", headless=True, device_scale_factor=2,
            args=[f"--disable-extensions-except={EXT}", f"--load-extension={EXT}", "--headless=new"])
        sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event("serviceworker")
        ext_id = sw.url.split("/")[2]
        flat = p.chromium.launch(channel="msedge")  # composites at exactly the store sizes (scale 1)
        page = flat.new_page(device_scale_factor=1)
        first = None
        for name, url, title, body in SHOTS:
            png = popup_png(ctx, ext_id, url)
            first = first or png
            img = f'<img class=pop src="data:image/png;base64,{base64.b64encode(png).decode()}">'
            page.set_viewport_size({"width": 1280, "height": 800})
            page.set_content(FRAME.format(w=1280, h=800, pad=110, big=76, small=26, gap=20, popw=380, wsize=34,
                                          word='', title=title, body=body, img=img))
            page.wait_for_timeout(300)
            page.screenshot(path=ROOT / f"screenshot-{name}.png")
            print("saved", f"screenshot-{name}.png")
        # Small promo tile
        img = f'<img class=pop src="data:image/png;base64,{base64.b64encode(first).decode()}">'
        page.set_viewport_size({"width": 440, "height": 280})
        page.set_content(FRAME.format(w=440, h=280, pad=28, big=40, small=14, gap=8, popw=150, wsize=0,
                                      word="", title="yoinkit", body="Videos, photos and whole channels.", img=img))
        page.wait_for_timeout(300)
        page.screenshot(path=ROOT / "promo-tile-440x280.png")
        print("saved promo-tile-440x280.png")
        flat.close()
        ctx.close()


if __name__ == "__main__":
    main()
