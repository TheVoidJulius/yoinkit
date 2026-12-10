const { api, supported, call, getPort, setPort, appUrl } = self.YOINKIT;
const $ = (id) => document.getElementById(id);
const SITE = { youtube: "YouTube", instagram: "Instagram", twitter: "X", tiktok: "TikTok" };
const QUALITIES = [["best", "Best"], ["1080", "1080p"], ["720", "720p"], ["audio", "Sound only"]];
const LIMITS = [[10, "Newest 10"], [25, "Newest 25"], [0, "All"]];
const RING = "M6 22C4 11 30 3 60 4s58 6 56 17c-2 12-36 16-62 15S5 33 9 18";

let url = null, info = null, quality = "best", limit = 25;

function note(text, kind = "") {
  const n = $("note");
  n.className = "note" + (kind ? " " + kind : "");
  n.textContent = text;
  n.hidden = !text;
}

function ring() {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  s.setAttribute("viewBox", "0 0 120 40"); s.setAttribute("preserveAspectRatio", "none"); s.setAttribute("aria-hidden", "true");
  const p = document.createElementNS("http://www.w3.org/2000/svg", "path"); p.setAttribute("d", RING); s.append(p);
  return s;
}

function group(label, options, current, pick) {
  const set = document.createElement("div"); set.className = "set";
  const l = document.createElement("span"); l.textContent = label; set.append(l);
  for (const [value, text] of options) {
    const b = document.createElement("button"); b.type = "button"; b.className = "opt"; b.textContent = text;
    b.setAttribute("aria-pressed", value === current);
    if (value === current) b.append(ring());
    b.onclick = () => { pick(value); render(); };
    set.append(b);
  }
  return set;
}

function clock(s) {
  if (!s) return "";
  s = Math.round(s);
  const m = Math.floor(s / 60), sec = String(s % 60).padStart(2, "0");
  return m >= 60 ? `${Math.floor(m / 60)}:${String(m % 60).padStart(2, "0")}:${sec}` : `${m}:${sec}`;
}

function render() {
  const isList = info.kind === "list";
  const photosOnly = info.kind === "post" && info.videos === 0;
  $("title").textContent = info.title || url;
  if (isList) {
    const where = info.list_kind === "playlist" ? "in this playlist" : info.list_kind === "channel" ? "on this channel" : "on this profile";
    $("sub").textContent = `${info.more ? info.count + "+" : info.count} videos ${where}`;
  } else {
    $("sub").textContent = info.uploader || "";
  }
  const edge = [SITE[info.platform], isList ? "" : info.max_height ? info.max_height + "P" : "",
    clock(info.duration), info.photos ? `${info.photos} PHOTO${info.photos === 1 ? "" : "S"}` : ""];
  $("edge").textContent = edge.filter(Boolean).join("   ").toUpperCase();

  const pic = $("pic"); pic.replaceChildren();
  const thumb = info.thumbnail || (info.items && info.items[0] && info.items[0].thumbnail);
  if (thumb) {
    const img = new Image(); img.alt = ""; img.referrerPolicy = "no-referrer"; img.src = thumb;
    img.onerror = () => { pic.replaceChildren(); const s = document.createElement("span"); s.textContent = SITE[info.platform]; pic.append(s); };
    pic.append(img);
  } else {
    const s = document.createElement("span"); s.textContent = SITE[info.platform] || ""; pic.append(s);
  }

  const box = $("choices"); box.replaceChildren();
  if (!photosOnly) box.append(group("Quality", QUALITIES, quality, (v) => { quality = v; api.storage.local.set({ quality: v }); }));
  if (isList) box.append(group("How many", LIMITS, limit, (v) => { limit = v; api.storage.local.set({ limit: v }); }));

  const go = $("go");
  if (isList) go.textContent = limit && (info.more || limit < info.count) ? `Yoink ${limit} videos` : "Yoink all videos";
  else if (photosOnly) go.textContent = `Yoink ${info.photos} photo${info.photos === 1 ? "" : "s"}`;
  else go.textContent = "Yoink it";
  $("card").hidden = false;
}

async function yoink() {
  $("go").disabled = true;
  try {
    const body = { url, quality };
    if (info.kind === "list") body.limit = limit || null;
    else { body.title = info.title; body.thumbnail = info.thumbnail; }
    await call("/api/download", body);
    note("Yoinked. It's downloading in the yoinkit app.", "ok");
    $("go").textContent = "Sent";
    setTimeout(() => window.close(), 1600);
  } catch (e) {
    note(e.message, "bad");
    $("go").disabled = false;
  }
}

async function currentUrl() {
  // ?url=… is only used when the popup is opened as a normal tab (handy for testing).
  const given = new URLSearchParams(location.search).get("url");
  if (given) return given;
  const [tab] = await api.tabs.query({ active: true, currentWindow: true });
  return tab && tab.url;
}

async function main() {
  const saved = await api.storage.local.get(["quality", "limit"]);
  quality = saved.quality || "best";
  limit = saved.limit ?? 25;
  url = await currentUrl();
  if (!url || !supported(url)) {
    note("Open a YouTube, Instagram, X or TikTok page, then click the yoinkit button. You can also right-click any link to those sites and choose Yoink this link.");
    return;
  }
  note("Looking it up");
  try {
    info = await call("/api/info", { url });
    note("");
    render();
  } catch (e) {
    if (e.offline) {
      note(e.message, "bad");
      $("port").value = await getPort();
      $("portform").hidden = false;
    } else {
      // No preview (e.g. a private post): still let the person try.
      info = { kind: "post", title: url, platform: null, videos: 1 };
      render();
      note(e.message, "bad");
    }
  }
}

$("go").onclick = yoink;
$("portform").onsubmit = async (e) => {
  e.preventDefault();
  try { await setPort($("port").value.trim()); } catch (err) { note(err.message, "bad"); return; }
  $("portform").hidden = true;
  $("open").href = await appUrl();
  main();
};
appUrl().then((u) => { $("open").href = u; });
main();
