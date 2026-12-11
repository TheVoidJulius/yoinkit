<p align="center">
  <img src="docs/banner.svg" alt="yoinkit: copy a link, yoink the video in top quality" width="100%">
</p>

<p align="center">
  <a href="https://github.com/TheVoidJulius/yoinkit/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/TheVoidJulius/yoinkit?style=flat-square&color=ff5a36&label=release"></a>
  <a href="https://github.com/TheVoidJulius/yoinkit/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/TheVoidJulius/yoinkit/total?style=flat-square&color=ff5a36"></a>
  <a href="https://github.com/TheVoidJulius/yoinkit/actions/workflows/ci.yml"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/TheVoidJulius/yoinkit/ci.yml?branch=main&style=flat-square&label=tests"></a>
  <img alt="Windows, macOS, Linux" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-2e2924?style=flat-square">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/github/license/TheVoidJulius/yoinkit?style=flat-square&color=2e2924"></a>
</p>

<p align="center">
  <b>One app for YouTube, Instagram, X/Twitter and TikTok.</b><br>
  Paste a link (or just copy it) and get the video in the highest quality there is, up to 4K, as a clean MP4.<br>
  Photo posts and carousels too: every image at full resolution.<br>
  No ads, no accounts, no sketchy websites. It runs on your own computer.
</p>

<p align="center">
  <a href="https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-windows-x64.exe"><b>⬇ Windows</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-macos-apple-silicon.dmg"><b>⬇ macOS (Apple Silicon)</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-macos-intel.dmg"><b>⬇ macOS (Intel)</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-linux-x64.tar.gz"><b>⬇ Linux</b></a>
  <br><sub>or visit <a href="https://thevoidjulius.github.io/yoinkit/">thevoidjulius.github.io/yoinkit</a>, which picks the right one for you</sub>
</p>

<br>

<p align="center">
  <img src="docs/demo.gif" alt="Demo: a YouTube Short is pasted and saved in 1080p, then an X post with seven photos; each download shows as a film negative that develops into the picture, then gets a green tick" width="760">
  <br><sub>Real speed, 20 seconds. <a href="https://thevoidjulius.github.io/yoinkit/">Website</a></sub>
</p>

---

## ✨ Why yoinkit

| | |
| --- | --- |
| 🎯 **Four sites, one box** | YouTube videos and Shorts, Instagram reels and video posts, X/Twitter videos, TikToks. Paste any of them in the same place. |
| 🏆 **Actually the best quality** | Sites serve high-res video and audio as separate streams. yoinkit grabs the best of each and merges them into one MP4, up to 4K/60fps. |
| 🎞 **Lives in your tray** | yoinkit sits in the system tray (menu bar on Mac) while it runs. Click it to open the app, and get a notification when a download finishes. |
| 🧩 **Browser button** | A Chrome, Edge and Firefox extension: click it on any video, post, playlist or channel page, or right-click a link and pick **Yoink this link**. |
| 📋 **Copy = download** | Clipboard mode watches what you copy. Copy a link in any app and it's already downloading. |
| 👀 **See it before you save it** | A preview shows the thumbnail, title, length and the highest resolution available. |
| 🖼 **Photos and carousels** | Instagram photo posts and carousels, X/Twitter photo posts, TikTok photo slideshows. Every image is saved at full size, and videos inside a carousel are saved too. |
| 🎞 **Playlists and channels** | Paste a YouTube playlist or channel (or a TikTok profile) and pick the newest 10, 25, 50 or all. Each one lands in its own folder. |
| 🎚 **Pick your size** | Best, 4K, 1440p, 1080p, 720p, 480p, or **sound only** (MP3). |
| 📱 **Plays everywhere** | Turn on *compatible* mode for H.264/AAC files that open on old TVs, phones and WhatsApp. |
| 📦 **Nothing to install** | One download per OS. ffmpeg is built in. No Python needed. |
| 🔒 **Private by design** | Runs 100% on your machine. The page only listens on `127.0.0.1`, and requests from other websites are blocked. |

<p align="center">
  <img src="docs/screenshots/channel.png" alt="A NASA channel link shows a film strip of its newest videos, with 'Newest 25' circled and a button that says Yoink 25 videos" width="760">
</p>

Downloads sit on a contact sheet. While a file downloads, its frame shows as a film negative and the picture develops across it as the bytes arrive. Finished frames get a green pencil tick.

<p align="center">
  <img src="docs/screenshots/downloads.png" alt="The downloads sheet: a 4K video 31% developed from negative to positive, a finished 7-photo X post, and a NASA channel group with 4 of 4 saved" width="760">
</p>

## 🚀 Get started

### Windows

1. Download **[yoinkit-windows-x64.exe](https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-windows-x64.exe)**.
2. Double-click it. The app opens in your browser and the yoinkit icon (a film frame) appears in the system tray, next to the clock. Look under the **^** arrow if it's hidden.
3. Paste a link and hit **Yoink it**. Closing the browser tab doesn't stop yoinkit: click the tray icon to open it again, and right-click it → **Quit yoinkit** when you're done.

> **"Windows protected your PC"?** The exe isn't code-signed yet, so SmartScreen doesn't know it. Click **More info → Run anyway**.

### macOS

1. Download the `.dmg` for your Mac: **[Apple Silicon (M1–M4)](https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-macos-apple-silicon.dmg)** or **[Intel](https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-macos-intel.dmg)**. Not sure? Apple menu → About This Mac → "Chip".
2. Open it and drag **yoinkit** into **Applications**.
3. Open yoinkit. It opens in your browser and puts its icon in the menu bar at the top of the screen (there's no Dock icon). Use that icon to open the app again or quit it.

> **"yoinkit can't be opened because Apple cannot verify it"?** The app isn't notarized yet. Open **System Settings → Privacy & Security**, scroll down and click **Open Anyway**. Or run this once in Terminal:
> ```bash
> xattr -dr com.apple.quarantine /Applications/yoinkit.app
> ```

### Linux

```bash
curl -LO https://github.com/TheVoidJulius/yoinkit/releases/latest/download/yoinkit-linux-x64.tar.gz
tar -xzf yoinkit-linux-x64.tar.gz
./yoinkit            # opens the app in your browser
```

Move `yoinkit` somewhere on your `PATH` (like `~/.local/bin`) to run it from anywhere. Built on Ubuntu 22.04, so it runs on most distros from 2022 onward. The tray icon needs a desktop with a system tray (on GNOME, the AppIndicator extension); without one, stop yoinkit with **Quit yoinkit** on the page or Ctrl+C.

### With Python (any OS)

```bash
pip install git+https://github.com/TheVoidJulius/yoinkit
yoinkit              # or the short version: yoink
```

Requires Python 3.10+.

## 🧰 Three ways to use it

**1. The app.** Run `yoinkit` with no arguments (or double-click it). Paste a link, or press <kbd>Ctrl</kbd>+<kbd>V</kbd> anywhere on the page.

**Browser button.** Download `yoinkit-browser-extension.zip` from the [latest release](https://github.com/TheVoidJulius/yoinkit/releases/latest) and unzip it, then:

- **Chrome / Edge / Brave:** open `chrome://extensions` (or `edge://extensions`), turn on **Developer mode**, click **Load unpacked** and pick the unzipped folder.
- **Firefox 121 or newer:** open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on** and pick `manifest.json`. Firefox removes hand-loaded add-ons when it closes, so this is mainly for trying it out until it's on Firefox Add-ons.

With the yoinkit app running, click the film-frame button on a YouTube, Instagram, X or TikTok page to see what's there and yoink it, or right-click any link to those sites → **Yoink this link** (uses the quality you picked last). The extension only talks to the yoinkit app on your own computer (`127.0.0.1`), and can only look up links and start downloads there. Started yoinkit with `--port`? The popup asks for the port the first time it can't find the app. Store listings: see [store/README.md](store/README.md).

**2. Clipboard mode.** Copy links from anywhere and they download in the background:

```console
$ yoinkit --watch
Watching the clipboard. Copy a YouTube, Instagram, X or TikTok link to download it (best).
Saving to ~/Downloads/yoinkit. Press Ctrl+C to stop.

  + [YouTube] queued  https://youtu.be/jNQXAC9IVRw
  ✓ [YouTube] saved   ~/Downloads/yoinkit/Youtube/Me at the zoo [jNQXAC9IVRw].mp4
  + [Instagram] queued  https://www.instagram.com/reel/Chunk8-jurw/
  ✓ [Instagram] saved   ~/Downloads/yoinkit/Instagram/Video by instagram [Chunk8-jurw].mp4
```

**3. The command line.** Great for scripts and batches:

```bash
yoinkit https://youtu.be/jNQXAC9IVRw            # best quality
yoinkit -q 720 <link> <link> <link>              # several at once, capped at 720p
yoinkit -q audio <link>                          # MP3 only
yoinkit -n 10 https://www.youtube.com/@NASA      # newest 10 videos of a channel
yoinkit <playlist link>                          # every video in a playlist
yoinkit -o ~/Videos/clips <link>                 # choose the folder
yoinkit --compatible <link>                      # H.264/AAC that plays on anything
```

Files go to `Downloads/yoinkit/<Site>/` unless you pick another folder.

<details>
<summary><b>All options</b></summary>

| Option | What it does |
| --- | --- |
| `-q, --quality` | `best` (default), `2160`, `1440`, `1080`, `720`, `480` or `audio` |
| `-o, --output` | Folder to save into |
| `-n, --limit` | For playlists, channels and profiles: only the newest N (default: all; 25 in clipboard mode) |
| `-w, --watch` | Clipboard mode |
| `--ui` | Open the app (the default when no links are given) |
| `--port` | Port for the app (default `8765`) |
| `--no-browser` | Start the app without opening a browser tab |
| `--no-tray` | Don't show the tray / menu bar icon; stop with Ctrl+C instead |
| `--cookies-from-browser` | Use your logged-in session from `chrome`, `firefox`, `edge`, `brave`, `opera`, `vivaldi`, `chromium` or `safari` |
| `--compatible` | Prefer H.264/AAC over AV1/VP9 |
| `-v, --verbose` | Show yt-dlp's own output |
| `--version` | Print the version |

</details>

## ❓ FAQ

<details>
<summary><b>Instagram says "login required" or "empty media response"</b></summary>

Instagram often blocks logged-out downloads. Run yoinkit with your browser's login:

```bash
yoinkit --cookies-from-browser chrome     # or firefox, edge, brave…
```

This also unlocks private, age-restricted and members-only videos you can see in your browser. Your cookies are only read locally and never sent anywhere except the site itself.
</details>

<details>
<summary><b>Where do my files go? Can I change it?</b></summary>

Into `Downloads/yoinkit`, in a folder per site (and per playlist or channel). Click **Change** next to "Saving to" at the top of the app to pick another folder; yoinkit remembers it. On the command line, `-o <folder>` overrides it for that run.
</details>

<details>
<summary><b>The video won't play on my TV / phone / old player</b></summary>

"Best" on YouTube is often AV1, a newer codec. VLC, browsers and Windows 11 handle it, but some devices don't. Use `--compatible` to get H.264/AAC instead.
</details>

<details>
<summary><b>A site stopped working</b></summary>

Sites change constantly. yoinkit uses <a href="https://github.com/yt-dlp/yt-dlp">yt-dlp</a> under the hood, which gets fixed fast, and a new yoinkit is released automatically within a day of every yt-dlp update. The app shows **"yoinkit x.y.z is out"** at the top when there's a newer version: download it and replace the old one. With Python, run `pip install -U yt-dlp`. Still broken? <a href="https://github.com/TheVoidJulius/yoinkit/issues/new/choose">Report it</a> with the link.
</details>

<details>
<summary><b>Can I download a whole playlist or channel?</b></summary>

Yes, for YouTube playlists and channels (`youtube.com/@name`, `/videos`, `/shorts`, `/streams`) and TikTok profiles. Pick how many of the newest you want; each video downloads on its own, so one failure doesn't stop the rest, and **Skip the rest** stops the ones not started yet. Got a video link that's part of a playlist (`watch?v=…&list=…`)? The preview offers the whole playlist too.

Whole Instagram and X profiles don't work: both sites only show profiles to logged-in users. For Instagram you can try `--cookies-from-browser chrome`.
</details>

<details>
<summary><b>Does it download photos or carousels?</b></summary>

Yes. Paste the post link like any other. yoinkit saves every image at the biggest size the site has (Instagram up to 1440 px, X at the original upload size), numbered `01`, `02`… in the order of the post. If a carousel mixes photos and videos, you get both. The quality buttons only affect videos; picking **Sound only** skips photos.
</details>

<details>
<summary><b>TikTok doesn't work for me</b></summary>

TikTok is blocked in some countries (for example India). yoinkit can't get around a network block.
</details>

## ⚙️ How it works

```mermaid
flowchart LR
    A["Your link<br/>(paste, copy or CLI)"] --> B["yoinkit<br/>detects the site,<br/>picks the format"]
    B --> C["yt-dlp<br/>finds the best<br/>video + audio streams"]
    C --> D["ffmpeg<br/>(built in)<br/>merges them"]
    D --> E["One MP4<br/>in Downloads/yoinkit"]
```

```
yoinkit/
  core.py       site detection, quality presets, the yt-dlp call
  photos.py     photo posts and carousels (Instagram, X, TikTok)
  lists.py      playlists, channels and profiles
  jobs.py       background download queue shared by the app and clipboard mode
  cli.py        command-line entry point
  clipboard.py  clipboard watcher
  web.py        local web server (Python standard library only)
  static/       the single-page app
packaging/      PyInstaller spec, icons and entry script for the standalone apps
docs/           banner, screenshots, and the script that takes them
```

## 🛠 Development

```bash
git clone https://github.com/TheVoidJulius/yoinkit
cd yoinkit
pip install -e ".[dev]"
pytest
```

Build a standalone app for your OS:

```bash
pip install . pyinstaller pillow
pyinstaller packaging/yoinkit.spec     # dist/yoinkit.exe, dist/yoinkit.app or dist/yoinkit
```

Pushing a tag like `v0.3.0` builds Windows, macOS (Apple Silicon + Intel) and Linux apps on GitHub Actions, tests each one with a real download, and attaches them to a release.

Refresh the screenshots with `python docs/screenshots.py` while `yoinkit --no-browser` is running.

## 🗺 Wishlist

- [x] Photos and image carousels
- [x] Playlists and channels (YouTube), profiles (TikTok)
- [ ] Whole Instagram and X profiles (both sites hide them from logged-out apps)
- [x] System tray / menu bar icon
- [x] Browser extension button ("yoink this page")
- [ ] Extension on Firefox Add-ons and Edge Add-ons (everything is ready in [store/](store/)). Not planned for the Chrome Web Store; Chrome and Brave users load it by hand.
- [ ] Signed Windows exe and notarized Mac app
- [ ] More sites (yt-dlp already supports over a thousand)

Pull requests are welcome. Pick something from the list or [open an issue](https://github.com/TheVoidJulius/yoinkit/issues) with an idea.

## ⚖️ Use it responsibly

yoinkit is a tool for saving things you're allowed to save: your own uploads, public-domain and Creative Commons media, material you have the creator's permission for, and copies for personal uses the law in your country allows.

- **You are responsible for what you download.** Downloading copyrighted material without permission may be illegal where you live, and it can break the terms of service of YouTube, Instagram, X and TikTok.
- **yoinkit does not get around protection.** It doesn't break DRM, paywalls, private accounts or logins. It only reaches what you could already watch in your browser (with `--cookies-from-browser`, what *your own* account can see).
- **Respect creators.** Don't re-upload other people's work, and credit them when you share.
- **No warranty.** yoinkit is provided as is, under the MIT license; the authors aren't liable for how it's used.
- **Not affiliated** with YouTube/Google, Instagram/Meta, X Corp or TikTok/ByteDance. Their names are used only to say which sites yoinkit works with.

Rights holders with a concern: please [open an issue](https://github.com/TheVoidJulius/yoinkit/issues) or contact the maintainer through GitHub.

## 📄 License

MIT. Built on the shoulders of [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense), [FFmpeg](https://ffmpeg.org) via [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg), and [PyInstaller](https://pyinstaller.org).

<p align="center"><br>If yoinkit saved you a trip to a sketchy downloader site, a ⭐ helps other people find it.</p>
