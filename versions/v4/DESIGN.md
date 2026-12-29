# V4 hero

[Open the profile preview](profile.html). The dark Pull quote sits beside the local MP4, which moves below the quote on phones. The GitHub README displays a transparent animated image that links to the MP4 and selects a still image for reduced motion. In the preview, click the clip or focus it and press Enter or Space to pause or play it.

V4 shares the V2 stack image and uses the V2 chart renderer. The project cards keep V2’s layout and copy, with a different animated icon for each repository.

## Stats refresh

The workflow runs at 00:23 and 12:23 UTC on `main` and supports manual runs. It refreshes GitHub activity, repository stats, the last push, and the seven-day WakaTime chart. It preserves the profile copy and artwork.

- Set the repository Actions secret `WAKATIME_TOKEN` to a WakaTime personal OAuth token with `read_stats`. The editor API key has write-only access. On an authorization error or stale response, the workflow keeps the previous chart. [WakaTime authentication](https://wakatime.com/developers#authentication)
- Set `PROFILE_GPG_PRIVATE_KEY` to the authorized signing key for the committer, `Anshul Choudhary <anshulchoudhary227@gmail.com>`. Set `PROFILE_GPG_FINGERPRINT` as an Actions variable and `PROFILE_GPG_PASSPHRASE` as a secret if required. Register the public signing key with GitHub for that identity. The workflow uses `itsmeradiant <95236614+itsmeradiant@users.noreply.github.com>` as the author and verifies the signature before pushing.
- GitHub supplies the workflow’s repository token. The old `GH_PAT` and `WAKATIME_API_KEY` secrets are unused by this workflow.

## Open-source libraries

- Lucide supplies the pipeline icons. The SVG icons are rendered into the animation frames. [Lucide license](https://github.com/lucide-icons/lucide/blob/main/LICENSE)
- resvg-js rasterizes the frames, and gifenc encodes the GIFs. These run at build time. GitHub loads the finished assets from the repository. [resvg-js](https://github.com/thx/resvg-js) · [gifenc](https://github.com/mattdesl/gifenc)
- Motion Canvas can export image sequences and is worth revisiting if the animation needs a timeline editor. Lottie Web can render Lottie compositions in the browser and would need an export step for this README. [Motion Canvas rendering](https://motioncanvas.io/docs/rendering/) · [Lottie Web](https://github.com/airbnb/lottie-web)

## Rebuild

From `versions/v4`, run `npm ci --ignore-scripts` and `npm run build:hero`. The renderer uses Arial and Consolas when installed. Image dimensions are defined in `build-hero.mjs`. Run `npm run build:hero -- --pipeline` to regenerate the earlier pipeline concept for reference.

Run `npm run build:projects` to regenerate the light and dark project cards from the V2 originals. The icon animations respect reduced-motion preferences.

After editing `README.md`, run `python build-preview.py` with `markdown-it-py` installed to regenerate `profile.html`. Add `--sync-root-readme` to update the [main README](../../README.md) with the same content and root-relative asset paths.
