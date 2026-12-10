// Shared by the popup and the background script.
// `self` is the page in the popup and the worker/background page in background.js.
self.YOINKIT = (() => {
  const api = globalThis.browser ?? globalThis.chrome;
  const DEFAULT_PORT = 8765;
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

  async function getPort() {
    const { port } = await api.storage.local.get("port");
    return Number(port) || DEFAULT_PORT;
  }

  async function setPort(port) {
    port = Number(port);
    if (!Number.isInteger(port) || port < 1024 || port > 65535) throw new Error("Use a port from 1024 to 65535.");
    await api.storage.local.set({ port });
  }

  async function appUrl() {
    return `http://127.0.0.1:${await getPort()}/`;
  }

  async function call(path, body) {
    const port = await getPort();
    let r;
    try {
      r = await fetch(`http://127.0.0.1:${port}${path}`, body === undefined ? {} : {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
    } catch {
      const e = new Error(`yoinkit isn't running on port ${port}. Open the yoinkit app, then try again.`);
      e.offline = true;
      throw e;
    }
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.error || `yoinkit answered ${r.status}`);
    return data;
  }

  return { api, DEFAULT_PORT, supported, call, getPort, setPort, appUrl };
})();
