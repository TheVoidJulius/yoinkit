// Shared by the popup and the background script.
// `self` is the page in the popup and the worker/background page in background.js.
self.YOINKIT = (() => {
  const api = globalThis.browser ?? globalThis.chrome;
  const APP = "http://127.0.0.1:8765";
  const HOSTS = ["youtube.com", "youtu.be", "youtube-nocookie.com", "instagram.com", "instagr.am",
                 "twitter.com", "x.com", "tiktok.com"];

  function supported(url) {
    try {
      const u = new URL(url);
      if (!/^https?:$/.test(u.protocol)) return false;
      const host = u.hostname.toLowerCase();
      return HOSTS.some((h) => host === h || host.endsWith("." + h));
    } catch { return false; }
  }

  async function call(path, body) {
    let r;
    try {
      r = await fetch(APP + path, body === undefined ? {} : {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
    } catch {
      const e = new Error("yoinkit isn't running. Open the yoinkit app, then try again.");
      e.offline = true;
      throw e;
    }
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.error || `yoinkit answered ${r.status}`);
    return data;
  }

  return { api, APP, supported, call };
})();
