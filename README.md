# CutTrace 0.1

Compare two local cuts with timestamped client feedback. Open index.html in a recent Chrome or Edge browser. No npm install or network connection is required for that workflow.

## Review

1. Select New review, choose two playable files, then paste notes or import CSV. For example, use a line like "00:06.5 Change the title". For a spreadsheet use Timecode and Comment headers. An HH:MM:SS:FF timecode needs the original integer frame rate. Use zero-based times and convert drop-frame codes to elapsed seconds.
2. Choose Compare cuts. Smaller intervals improve temporal coverage but take more seeks. Use short H.264 MP4 proxies where possible. Limit 150 notes and 12,000 scan samples. Proxies should have the same timing and aspect ratio as the corresponding exports.
3. Check each match manually. Scrub the revised cut and choose Use revised frame to override a result. Select No match to remove an unreliable suggestion. Record a decision and response.
4. Export the CSV and HTML report before reloading or starting another job. Open the report separately to print or save as PDF. These exports contain private comments and the HTML includes still frames. Sharing is manual.

## Desktop development

Use a current Node.js LTS with npm. Run npm test from this folder to test parsing, matching and report utilities without dependencies. Run `npm ci` to install the pinned development dependencies, then `npm start`. Run `npm run pack` for an unpacked desktop build or `npm run dist` to generate platform-specific distributables on a supported native build host. Test on each target OS. Signing, notarization and distribution credentials are not configured.

## Automated tests

Run `npm test` for the 21 dependency-free checks. To run the end-to-end test, use Python 3.10+, Node, Chromium and FFmpeg with libx264 available.

```sh
python -m pip install playwright
python -m playwright install chromium  # only if Chromium is unavailable
python browser_test.py
```

Set `CHROMIUM` to a specific Chromium executable if needed. The test generates two temporary H.264 MP4 files with a known two-second trim, checks three revised timestamps and plays the video. It tests importing notes, correcting a match, exporting a report, extracting the app ZIP, cancelling analysis and reloading the saved app. It checks page widths at 375, 768 and 1280 pixels and asserts that the app makes no HTTP requests. The test loads the local HTML content directly into Chromium.

## How it works

Video seeks use the browser decoder. The app compares RGB samples in a 16 by 9 grid, checks the surrounding sequence, then searches nearby times at a finer interval. Match scores are uncalibrated heuristics. The pixel difference reads a 160 by 90 version of each frame. Camera motion and compression can cause differences. Similar frames, fades and duplicate titles can produce incorrect locations. No audio analysis, OCR or automatic approval. A missing match does not prove deletion. Reports are snapshots, not reloadable projects.

## Release checklist

The source is licensed under [Apache 2.0](LICENSE). Include the license and applicable attribution when redistributing. Review third-party notices for desktop builds. Validate real codecs, large projects, cancellation, matched frames and exports on your release targets.
