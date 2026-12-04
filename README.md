# MultiScreen Studio v0.1.0
Local-first synchronized video wall. One video element, WebGL2 instancing or repeated Canvas 2D pattern. Up to 10,000 configurable virtual tiles, not devices, viewers, or separate social sessions.

## Run
Extract the ZIP. Open `www/index.html` in a compatible desktop browser or serve `www` with `python -m http.server 8080 --directory www` and visit localhost:8080. On Android use an HTTPS-hosted site, then Chrome > Add to Home screen. Import an owned video, select a display count, press Play. Use Fit all, zoom, pinch and pan. Playlists are session-only. Save/Restore uses project name and localStorage; reselect media after reopening. Demo assets are included in ZIP; Git checkout can regenerate them with `python3 scripts/generate-assets.py` (requires ffmpeg).

## Tests
`npm test` checks JavaScript syntax and assets. Optional `python scripts/browser-smoke.py` requires Playwright, Chromium, and permission to use its test browser. See BENCHMARKS.md and TEST_REPORT.md. No phone performance promise.

## Deploy
Keep private unless you explicitly choose otherwise. On a supported GitHub plan, Settings > Pages > GitHub Actions, then run Deploy web and PWA. For Android, Actions > Android debug APK > Run workflow > download artifact from successful run. No APK has been verified yet. Do not assume a private Pages deployment is private to visitors; check visibility settings. See DEPLOYMENT.md.
