# Launch kit

Drafts for launch day. Edit them into your own voice before posting: communities can tell a copy-pasted launch, and most of them want to hear from the person who built it.

Links used below:
- Site: https://thevoidjulius.github.io/yoinkit/
- Repo: https://github.com/TheVoidJulius/yoinkit
- Demo GIF: `docs/demo.gif` (upload it directly where images are allowed; the MP4 is `site/demo.mp4`)

## Before posting

- [ ] Download each build from the latest release on a clean machine (or ask a friend on a Mac) and run one download.
- [ ] Firefox and Edge add-on listings approved, or remove the extension line from the posts.
- [ ] Turn on GitHub Discussions if you want questions kept out of Issues.
- [ ] Keep a copy of the repo somewhere other than GitHub (a GitLab or Codeberg mirror, or a local bare clone). Downloader projects sometimes get takedown requests; a mirror means you don't lose your history.
- [ ] Post on a weekday morning US time (Tuesday to Thursday, around 8 to 10 am Eastern). Space the posts out over a few days instead of all at once.
- [ ] Block out the first two hours after each post to answer comments. Replies early on matter more than the post itself.

## Things not to say

Rules of thumb that keep posts from being removed and keep the project out of trouble:

- No "rip music", "download anything from Netflix/Spotify", "bypass", or "free movies". yoinkit doesn't do any of that, and saying it invites takedowns.
- Don't name it as a replacement for a specific paid tool or site.
- Credit yt-dlp clearly. People will ask "isn't this just yt-dlp?" (see the answer below).

## Show HN

**Title** (80 characters max):

> Show HN: Yoinkit – a desktop app for saving videos and photo posts, built on yt-dlp

**Text:**

> I kept sending friends to sketchy ad-filled websites to save a video, or telling them to install Python and learn yt-dlp flags. yoinkit is the in-between: a small app for Windows, Mac and Linux that opens a page in your browser, you paste a link, and it saves the best quality as a normal MP4.
>
> What it adds on top of yt-dlp:
> - Bundled ffmpeg, so 4K YouTube (separate video and audio streams) just works, no setup.
> - Photo posts and carousels from Instagram, X and TikTok, every image at full size. yt-dlp mostly skips images.
> - Playlists and channels with "newest 10/25/50/all", one folder each.
> - A tray icon, a clipboard mode (copy a link, it downloads) and a browser button.
> - A new release goes out automatically whenever yt-dlp ships a fix, and the app tells you there's an update.
>
> Everything runs locally: the UI is served from 127.0.0.1, no accounts, no analytics. The browser extension only talks to the app on your machine.
>
> It's Python (standard-library HTTP server and a single HTML page, no framework), packaged with PyInstaller. CI downloads real posts from each site every week to catch breakage.
>
> Caveats: the exe and Mac app aren't signed yet, so you'll get a SmartScreen / Gatekeeper prompt. Instagram often needs your browser login (`--cookies-from-browser`).
>
> I'd love feedback on what breaks, and on the UI (it's designed like a photographer's light table: downloads show as film negatives that develop).
>
> https://github.com/TheVoidJulius/yoinkit

**Likely questions and answers:**

- *Isn't this just a yt-dlp GUI?* Yes, yt-dlp does the hard part and it gets the credit. The app adds the photo handling, the bundled ffmpeg, list handling, a packaged app non-technical people can open, and auto-releases that track yt-dlp.
- *Why a browser UI instead of a native window?* One UI for three operating systems with no GUI toolkit to bundle. The tray icon makes it feel like an app.
- *Why not Electron?* The whole app is a Python process plus one HTML file, and it uses the browser you already have instead of shipping another one.
- *Is it legal?* It's for what you're allowed to save: your own uploads, Creative Commons, things you have permission for. It doesn't break DRM or paywalls. The README has the full disclaimer.

## Reddit

Read each subreddit's rules the day you post; self-promotion rules change. Use the demo GIF as the post image where allowed.

### r/opensource

**Title:** I made yoinkit, an open-source app for saving videos and photo carousels from YouTube, Instagram, X and TikTok (MIT, built on yt-dlp)

> Hi all. yoinkit is a small desktop app (Windows, Mac, Linux) that wraps yt-dlp in something my non-technical friends can use: paste a link, pick a quality, done. It also saves photo posts and carousels at full size, and whole playlists or channels.
>
> It's MIT licensed, fully local (no accounts, no telemetry), and releases itself automatically when yt-dlp ships a fix. Contributions are welcome, especially testing on Linux desktops and Macs, and the open items in the wishlist (whole Instagram/X profiles).
>
> Repo: https://github.com/TheVoidJulius/yoinkit
> Site: https://thevoidjulius.github.io/yoinkit/
>
> Happy to answer anything about how it's built.

### r/DataHoarder

**Title:** yoinkit: save whole YouTube channels/playlists and Instagram/X carousels at full resolution, with one folder per channel

> For archiving your own or Creative Commons stuff without remembering yt-dlp flags:
>
> - Channels and playlists: pick newest 10 / 25 / 50 / all; each lands in its own folder, failures don't stop the rest.
> - Photo posts: every image at the biggest size the site serves (X at original upload size, Instagram up to 1440 px), numbered in post order.
> - Video: best quality up to 4K merged into MP4 (bundled ffmpeg), or `--compatible` for H.264 when your TV chokes on AV1.
> - Filenames include the post ID, so re-runs don't duplicate.
>
> It's free and open source (MIT), runs locally, and power users still get a CLI (`yoinkit -n 50 <channel>`).
>
> https://github.com/TheVoidJulius/yoinkit
>
> What would you want for archiving that isn't there? Metadata sidecar files are on my list if people want them.

(Only promise metadata files if you plan to build them.)

### r/software

**Title:** I made a free app for saving videos and photos from YouTube, Instagram, X and TikTok, with no ads and no account

> I got tired of downloader websites full of pop-ups, so I made a small app instead. You paste a link and it saves the video in the best quality (up to 4K), or every photo from a post or carousel. It also does whole playlists and channels.
>
> Free, open source, works on Windows, Mac and Linux, and nothing leaves your computer.
>
> https://thevoidjulius.github.io/yoinkit/
>
> First launch shows a "Windows protected your PC" / "Apple cannot verify" prompt because it isn't signed yet; the site explains how to get past it.

## Product Hunt

- **Name:** yoinkit
- **Tagline** (60 characters max): `Paste a link, keep the video, photos or the whole channel`
- **Topics:** Productivity, Open Source, Video, Mac, Windows
- **Gallery:** the demo GIF first, then `docs/screenshots/preview.png`, `channel.png`, `downloads.png`, and `store/promo-tile-440x280.png` as the thumbnail.

**Description:**

> yoinkit is a free, open-source app for Windows, Mac and Linux that saves videos, photos, playlists and whole channels from YouTube, Instagram, X and TikTok, in the best quality available. No ads, no account, and everything happens on your own computer.

**Maker's first comment:**

> Hey Product Hunt! I built yoinkit because every way to save a video was either an ad-covered website or a command-line tool my friends would never touch.
>
> Paste a link (or just copy it: there's a clipboard mode), choose a quality and it's saved. Photo carousels come out as full-size images, channels as folders. There's a browser button and a tray icon so it stays out of the way.
>
> Under the hood it's the excellent yt-dlp, and a new version of yoinkit ships automatically whenever yt-dlp fixes a site, so it keeps working.
>
> I'd really like to hear what breaks for you, and what you'd add next.

## X / Twitter

Attach the demo GIF or MP4 to the first post.

> I made yoinkit: paste a link, keep the video.
>
> Free app for Windows, Mac and Linux. YouTube up to 4K, Instagram and X photo carousels at full size, whole channels and playlists. No ads, no account, runs on your computer.
>
> https://thevoidjulius.github.io/yoinkit/

Reply to your own post:

> It's open source and built on yt-dlp. A new release goes out automatically whenever yt-dlp ships a fix, so sites changing doesn't leave you stuck.
>
> https://github.com/TheVoidJulius/yoinkit

## After launch

- Reply to every issue in the first week, even if only "Thanks, looking into it".
- Pin an issue for "Site X stopped working" so duplicates collapse into one thread.
- Check the weekly Live site check workflow (Actions tab). A red run is usually the first sign a site changed.
