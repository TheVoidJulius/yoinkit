"""Load the browser extension into real Firefox and check it talks to a running yoinkit.

Run by CI (see .github/workflows/ci.yml) with yoinkit already serving on 127.0.0.1:8765:

    python ci/firefox_extension_check.py path/to/extension.zip
"""

import json
import sys
import time
import urllib.request

from selenium import webdriver
from selenium.webdriver.common.by import By

UUID = "6f1b2c3d-1111-4222-8333-944455556666"
PHOTOS = "https://x.com/NASA/status/2130037478379663637"  # X works from CI; YouTube bot-checks it


def open_page(d, url: str) -> None:
    """Open an extension page in a fresh tab. Firefox blocks WebDriver from navigating to
    moz-extension:// directly, so the tab is opened from the browser's own (chrome) context."""
    before = set(d.window_handles)
    with d.context(d.CONTEXT_CHROME):
        d.execute_script(
            "gBrowser.selectedTab = gBrowser.addTab(arguments[0], "
            "{triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal()});", url)
    for _ in range(40):
        new = set(d.window_handles) - before
        if new:
            d.switch_to.window(new.pop())
            break
        time.sleep(0.1)
    for _ in range(50):
        if d.execute_script("return document.readyState") == "complete" and d.current_url.startswith("moz-extension"):
            return
        time.sleep(0.1)


def wait_note(d):
    for _ in range(240):
        if d.find_element(By.ID, "note").text != "Looking it up":
            return
        time.sleep(0.25)


def main(xpi: str) -> None:
    o = webdriver.FirefoxOptions()
    o.add_argument("-headless")
    o.set_preference("extensions.webextensions.uuids", json.dumps({"yoinkit@thevoidjulius.github.io": UUID}))
    # geckodriver's --allow-system-access lets the test open extension pages (see open_page).
    service = webdriver.FirefoxService(service_args=["--allow-system-access"])
    d = webdriver.Firefox(options=o, service=service)
    try:
        print("Firefox", d.capabilities.get("browserVersion"))
        d.install_addon(xpi, temporary=True)
        time.sleep(1.5)

        open_page(d, f"moz-extension://{UUID}/popup.html?url=https://example.com/")
        time.sleep(1)
        assert "Open a YouTube" in d.find_element(By.ID, "note").text, "unsupported-site message missing"

        open_page(d, f"moz-extension://{UUID}/popup.html?url={PHOTOS}")
        wait_note(d)
        go = d.find_element(By.ID, "go").text
        print("popup button:", go, "| note:", d.find_element(By.ID, "note").text or "-")
        assert go == "Yoink 7 photos", go
        d.find_element(By.ID, "go").click()
        time.sleep(1.5)
        assert d.find_element(By.ID, "note").text.startswith("Yoinked"), d.find_element(By.ID, "note").text

        # The right-click handler, run inside the extension.
        open_page(d, f"moz-extension://{UUID}/_generated_background_page.html")
        time.sleep(1)
        res = d.execute_async_script("""const done = arguments[arguments.length - 1];
          onMenuClick({menuItemId: 'yoink-link', linkUrl: arguments[0]}, {id: undefined})
            .then(() => done('ok')).catch((e) => done('error ' + e));""", PHOTOS)
        assert res == "ok", res

        time.sleep(1)
        jobs = json.load(urllib.request.urlopen("http://127.0.0.1:8765/api/jobs"))["jobs"]
        print("jobs in the app:", len(jobs))
        assert len(jobs) == 2, jobs
        print("Firefox extension check passed")
    finally:
        d.quit()


if __name__ == "__main__":
    main(sys.argv[1])
