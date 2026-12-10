# Putting the extension in the stores

Everything a store asks for is in this folder. The listing text is in [listing.md](listing.md), the images are next to it, and the privacy policy is [docs/PRIVACY.md](../docs/PRIVACY.md) (link to it as `https://github.com/TheVoidJulius/yoinkit/blob/main/docs/PRIVACY.md`).

The package to upload is `yoinkit-browser-extension.zip` from the [latest release](https://github.com/TheVoidJulius/yoinkit/releases/latest). It's the same file for every store.

Once a store has the add-on, the release workflow can publish new versions there by itself (see [Automatic updates](#automatic-updates)).

| Store | Cost | Review | Notes |
|---|---|---|---|
| [Firefox Add-ons](https://addons.mozilla.org/developers/) | Free | Usually a few days | Many video downloaders are listed there already. Start here. |
| [Microsoft Edge Add-ons](https://partner.microsoft.com/dashboard/microsoftedge/) | Free | Up to 7 business days | |
| [Chrome Web Store](https://chrome.google.com/webstore/devconsole) | One-time US$5 | Days to weeks | **May be rejected.** Its policy forbids helping download copyrighted media without permission, and reviewers have rejected tools for YouTube downloading specifically. Chrome and Brave users can always load the extension by hand, as the main README explains. |

## Firefox Add-ons

1. Sign in at <https://addons.mozilla.org/developers/> with a Firefox account (free).
2. **Submit a New Add-on** → **On this site** → upload the zip.
3. When it asks for source code: say no. The extension isn't minified or built, so reviewers can read it as uploaded.
4. Fill in the listing from [listing.md](listing.md): name, summary, description, category **Photos, Music & Videos**, support link, privacy policy link, and the three `screenshot-*.png` files.
5. Submit. You'll get an email when it's approved.

## Microsoft Edge Add-ons

1. Register at <https://partner.microsoft.com/dashboard/microsoftedge/> (free, individual account).
2. **Create new extension** → upload the zip.
3. **Availability:** public, all markets. **Properties:** category **Productivity**, privacy policy link, support link.
4. **Store listing:** text from [listing.md](listing.md), the screenshots, and `promo-tile-440x280.png` as the small promotional tile. The logo is `extension/icons/128.png`.
5. **Submit**, and paste the reviewer note from [listing.md](listing.md) when it asks for testing notes.

## Chrome Web Store

_Skipped for now (US$5 fee, and a real chance of rejection). Kept here in case that changes._

1. Sign in at <https://chrome.google.com/webstore/devconsole>, pay the one-time US$5 registration fee and verify your email.
2. **New item** → upload the zip.
3. **Store listing:** text, category **Tools**, the screenshots and `promo-tile-440x280.png`.
4. **Privacy:** paste the single-purpose statement and the permission reasons from [listing.md](listing.md). Under data use, tick that it collects no user data, and add the privacy policy link.
5. **Submit for review.** If it's rejected for "downloading copyrighted content", that's the policy issue above. You could reply that it only sends the page address to an app on the user's own computer, but expect that not to be enough.

## Automatic updates

After the first approval, add these as **repository secrets** (GitHub → Settings → Secrets and variables → Actions). Then every `v*` release also uploads the new version to that store. A store whose secrets are missing is skipped.

| Store | Secrets | Where to get them |
|---|---|---|
| Firefox | `AMO_JWT_ISSUER`, `AMO_JWT_SECRET` | <https://addons.mozilla.org/developers/addon/api/key/> → **Generate new credentials** |
| Edge | `EDGE_PRODUCT_ID`, `EDGE_CLIENT_ID`, `EDGE_API_KEY` | Partner Center → Microsoft Edge → **Publish API** (product ID is on the extension's overview page) |
| Chrome | `CHROME_EXTENSION_ID`, `CHROME_CLIENT_ID`, `CHROME_CLIENT_SECRET`, `CHROME_REFRESH_TOKEN` | [Chrome Web Store API guide](https://developer.chrome.com/docs/webstore/using-api) |

The release workflow sets the extension's version from the tag (`v0.7.0` → `0.7.0`), so every release has a new number, which the stores require.

## Retaking the images

With yoinkit running (`yoinkit --ui --no-browser`):

```
pip install playwright
python store/make_assets.py
```
