# yoinkit privacy policy

_Last updated: 11 December 2026 (added the update check)_

This covers the yoinkit app and the yoinkit browser extension.

**yoinkit collects nothing.** There are no accounts, no analytics, no ads, no tracking and no yoinkit servers.

## What the extension does with data

- When you click the yoinkit button or choose **Yoink this link**, the extension reads the address of that one page or link.
- It sends that address only to the yoinkit app running on your own computer, at `http://127.0.0.1` (port 8765 unless you changed it). Nothing leaves your computer through the extension.
- It stores up to three settings in your browser: your last quality choice, how many videos to take from a channel, and the port number if you changed it. These never leave your browser.
- It does not read page contents, browsing history, cookies, passwords or anything else.

## What the app does with data

- The app downloads the video or photos you asked for directly from the site that hosts them (YouTube, Instagram, X or TikTok), using [yt-dlp](https://github.com/yt-dlp/yt-dlp). Those sites see that request the same way they see your browser.
- Files are saved to a folder on your computer that you choose.
- The folder you choose is remembered in a small settings file on your computer.
- Once a day the app asks GitHub for the version number of the latest yoinkit release, to tell you when an update is out. GitHub sees that request like any web visit. Nothing about you or your downloads is included. Turn it off with `--no-update-check`.
- If you start the app with `--cookies-from-browser`, it reads your login cookies for those sites from your browser, on your computer, only to make that download. They are not stored or sent anywhere else.

## Contact

Questions or concerns: open an issue at <https://github.com/TheVoidJulius/yoinkit/issues>.
