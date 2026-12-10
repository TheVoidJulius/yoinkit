# Store listing text

## Name

yoinkit

## Short description / summary (under 132 characters)

Send the video, photo post, playlist or channel you're looking at to the yoinkit app and save it in the best quality.

## Description

yoinkit is the browser button for the free yoinkit app (https://github.com/TheVoidJulius/yoinkit). The app does the downloading on your computer; this button tells it what to download.

On a YouTube, Instagram, X or TikTok page, click the yoinkit button. You'll see what's there (a video, a photo post, a playlist or a whole channel), pick the quality, and click Yoink it. The app saves it to your Downloads folder.

You can also right-click any link to those sites and choose "Yoink this link".

What it can save:
• Videos up to 4K, or just the sound as MP3
• Photo posts and carousels at full size
• YouTube playlists and channels (pick the newest 10, 25 or all)

Needs the yoinkit app (Windows, macOS or Linux), free from https://github.com/TheVoidJulius/yoinkit/releases. If the app isn't running, the button tells you.

Private by design: the extension only talks to the yoinkit app on your own computer (127.0.0.1). No accounts, no analytics, nothing sent anywhere else.

Only download what you have the right to.

## Category

- Firefox: Photos, Music & Videos
- Edge: Productivity
- Chrome: Tools

## Links

- Homepage / support: https://github.com/TheVoidJulius/yoinkit
- Support (issues): https://github.com/TheVoidJulius/yoinkit/issues
- Privacy policy: https://github.com/TheVoidJulius/yoinkit/blob/main/docs/PRIVACY.md

## Single purpose (Chrome)

Send the address of the current page, or of a right-clicked link, to the yoinkit desktop app running on the user's own computer, so the app can download that video or photo post.

## Permission reasons (Chrome and Edge)

- **activeTab:** to read the address of the page the user is on, only when they click the yoinkit button.
- **contextMenus:** to add "Yoink this link" and "Yoink this page" to the right-click menu.
- **storage:** to remember the user's quality choice, how many videos to take from a channel, and the app's port number.
- **Host permission http://127.0.0.1/\*:** to talk to the yoinkit app on the user's own computer. The extension contacts no other server.
- **Remote code:** none. All code is in the package.

## Data use (Chrome)

Collects no user data. Not sold, not transferred, not used for anything unrelated to the single purpose.

## Note for reviewers

This extension does nothing on its own: it sends a page address to the yoinkit desktop app on the same computer, over http://127.0.0.1:8765. To test it:

1. Download and run the yoinkit app for your system from https://github.com/TheVoidJulius/yoinkit/releases/latest (or `pip install git+https://github.com/TheVoidJulius/yoinkit` and run `yoinkit`).
2. Open https://x.com/NASA/status/2130037478379663637 and click the yoinkit button. It should show "Yoink 7 photos".
3. Click it. The app downloads the seven public NASA images to Downloads/yoinkit.

With the app closed, the popup shows "yoinkit isn't running".
