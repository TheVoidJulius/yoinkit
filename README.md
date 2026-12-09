# vidsnag

**Paste a link, get the video in top quality.** YouTube, Instagram, X/Twitter and TikTok in one place.

vidsnag is a friendly front end for [yt-dlp](https://github.com/yt-dlp/yt-dlp), the engine that does the hard work of reading each site. You get three ways to use it:

- **Web UI**: run `vidsnag`, paste a link, see a preview, pick a quality, done.
- **Clipboard mode**: run `vidsnag --watch` and every supported link you copy downloads by itself.
- **Command line**: `vidsnag <link>` for scripts and quick grabs.

## Features

- One tool for **YouTube** (videos, Shorts), **Instagram** (reels, video posts), **X/Twitter** and **TikTok**
- **Best quality by default**: separate high-res video and audio streams are merged into one MP4
- Quality presets: Best, 4K, 1440p, 1080p, 720p, 480p, or **Audio only (MP3)**
- `--compatible` mode picks H.264/AAC so the file plays on any device or app
- ffmpeg is bundled through `imageio-ffmpeg`, so there is nothing else to install
- Download queue with live progress, speed and an "Open folder" button
- The web UI only listens on `127.0.0.1` and rejects requests from other websites

## Install

Requires Python 3.10 or newer.

```bash
pip install git+https://github.com/TheVoidJulius/vidsnag
```

Or from a clone:

```bash
git clone https://github.com/TheVoidJulius/vidsnag
cd vidsnag
pip install -e .
```

## Use it

```bash
vidsnag                                   # opens the web UI in your browser
vidsnag --watch                           # copy links anywhere, they download automatically
vidsnag https://youtu.be/jNQXAC9IVRw      # download one link at the best quality
vidsnag -q 720 <link> <link> ...          # several links, capped at 720p
vidsnag -q audio <link>                   # MP3 only
vidsnag -o D:/Videos <link>               # choose the folder
```

Files are saved to `~/Downloads/vidsnag/<Site>/` unless you pass `-o`.

| Option | What it does |
| --- | --- |
| `-q, --quality` | `best` (default), `2160`, `1440`, `1080`, `720`, `480` or `audio` |
| `-o, --output` | Folder to save into |
| `-w, --watch` | Clipboard mode |
| `--ui` / `--port` | Open the web UI (default port 8765) |
| `--cookies-from-browser` | Use your logged-in session from `chrome`, `firefox`, `edge`, `brave`, … |
| `--compatible` | Prefer H.264/AAC over AV1/VP9 for maximum compatibility |
| `-v, --verbose` | Show yt-dlp's own output |

## Tips and known limits

- **Instagram** often blocks logged-out downloads. If you see "empty media response" or a login error, run with `--cookies-from-browser chrome` (or the browser where you are logged in). The same works for private, age-restricted or members-only videos on other sites.
- **"Best" on YouTube is often AV1 video.** Modern players (VLC, browsers, Windows 11 Media Player) handle it. If something won't play the file, use `--compatible`.
- **Photos and image carousels** are not downloaded, only videos.
- **TikTok** is not reachable in some countries (for example India). vidsnag can't get around a network block.
- Sites change all the time. If a site breaks, update yt-dlp first: `pip install -U yt-dlp`.

## Use it responsibly

Only download content you own or have permission to save. Respect creators' rights and each platform's terms of service. vidsnag does not bypass DRM or paywalls.

## Development

```bash
pip install -e ".[dev]"
pytest
python -m vidsnag --help
```

The code is small and split by job:

```
vidsnag/
  core.py       platform detection, quality presets, the yt-dlp call
  jobs.py       background download queue shared by the UI and clipboard mode
  cli.py        command-line entry point
  clipboard.py  clipboard watcher
  web.py        local web server (standard library only)
  static/       the single-page UI
```

Ideas and pull requests are welcome: more sites (yt-dlp already supports over a thousand), a system-tray app, a browser extension button, or a packaged Windows `.exe`.

## License

MIT. vidsnag builds on [yt-dlp](https://github.com/yt-dlp/yt-dlp) (Unlicense) and [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg).
