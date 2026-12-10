// Right-click menu: "Yoink this link" on supported links, "Yoink this page" on supported pages.
if (typeof importScripts === "function") importScripts("shared.js");  // Chrome service worker
const { api, call } = self.YOINKIT;

const PATTERNS = ["youtube.com", "youtu.be", "instagram.com", "twitter.com", "x.com", "tiktok.com"]
  .flatMap((h) => [`*://${h}/*`, `*://*.${h}/*`]);

function setUp() {
  api.contextMenus.removeAll(() => {
    api.contextMenus.create({ id: "yoink-link", title: "Yoink this link", contexts: ["link"], targetUrlPatterns: PATTERNS });
    api.contextMenus.create({ id: "yoink-page", title: "Yoink this page", contexts: ["page", "video", "image"], documentUrlPatterns: PATTERNS });
  });
}
api.runtime.onInstalled.addListener(setUp);
api.runtime.onStartup?.addListener(setUp);

const clearTimers = new Map();  // tab id -> timer, so a new badge isn't wiped by an older one's timer

function flash(tabId, text, color) {
  api.action.setBadgeBackgroundColor({ color, tabId });
  api.action.setBadgeText({ text, tabId });
  clearTimeout(clearTimers.get(tabId));
  clearTimers.set(tabId, setTimeout(() => api.action.setBadgeText({ text: "", tabId }), 4000));
}

async function onMenuClick(info, tab) {
  const url = info.menuItemId === "yoink-link" ? info.linkUrl : (info.pageUrl || tab?.url);
  const { quality = "best", limit = 25 } = await api.storage.local.get(["quality", "limit"]);
  try {
    await call("/api/download", { url, quality, limit: limit || null });
    flash(tab?.id, "✓", "#2e7d4f");
  } catch (e) {
    flash(tab?.id, "!", "#d3242b");
    api.action.setTitle({ title: e.message, tabId: tab?.id });
  }
}
api.contextMenus.onClicked.addListener(onMenuClick);
