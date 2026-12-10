# b1-labels – web app for printing custom labels on a NIIMBOT B1

Talk to the user in Hebrew (short). The app UI and the in-app guide are Hebrew (RTL).

## What it is
A single-file web app (no server, no install) that designs and prints labels on the user's
**NIIMBOT B1** (203 dpi, 48 mm print width) with **50×30 mm** gap labels (roll `B1-DB-50x30`).
Connects over **Web Bluetooth** (Chrome desktop + Android Chrome) or **Web Serial/USB** (desktop Chrome/Edge).
iPhone/Safari is not supported (no Web Bluetooth).

Uses: home, electronics, labels for the kid, FPV drones. Key feature: split one 50×30 label into
2 or 3 different small labels with printed dashed cut lines (cut with scissors).

## Files
- `src/app.html` – **edit this**: all UI, CSS, layouts, presets, rendering and print logic (one IIFE).
- `src/guide.html` – the Hebrew user guide (a `<details id="guide">`), injected at `<!--GUIDE-->`.
- `vendor/` – `niimbluelib.min.js` (@mmote/niimbluelib 0.50.0, MIT – the protocol engine from NiimBlue),
  `qrcode.js` (qrcode-generator 2.0.4, MIT), `icons.json` (74 curated Lucide icons, ISC – `[key, group, keywords(he+en), svgInner]`;
  regenerate from `npm pack lucide-static`). See `vendor/README.md`.
- `build.py` – inlines vendor libs, icons and guide into `src/app.html` → **`index.html`** (the deliverable; do not hand-edit).
- `tools/smoke_test.py` – headless Chromium: clicks every layout, battery preset and part style, searches icons,
  fails on JS errors, writes screenshots to `tools/out/` (git-ignored).

Workflow: edit `src/app.html` → `python build.py` → `python tools/smoke_test.py` → commit & push.

## Hosting (needed for the phone)
GitHub Pages serves `index.html` from the repo root, branch `main`. Web Bluetooth needs HTTPS
(file:// works on the desktop only). Push to `main` = deploy (takes ~1 min).

## How it works
- Canvas 384×240 px = 48×30 mm at 8 dots/mm, `printDirection: "top"` (same as NiimBlue's B1 48×30 preset).
- `render()` draws the label; `printCanvas()` re-renders without UI marks and thresholds to pure
  black/white (the encoder prints ANY non-white pixel, so anti-aliasing must be removed).
- Print: `ImageEncoder.encodeCanvas(canvas, PageColorType.SingleColor, "top")` →
  `client.protocol.newPrintTask(client.getPrintTaskType() || "B1", {totalPages, density, pageColor, …})`
  → `printInit / printPage / waitForFinished / printEnd`. Reference: niimbluelib `example/web/main.js`.
- Layouts (`rects()`): one, two (ratio), three, rows (ratio), rows3 (3×48×10 mm), rows4 (4×48×7.5 mm),
  big2 (1 big + 2 stacked, ratio), quad. Part 1 is on the right (RTL) / top.
- Part = `{type: 'text'|'qr', title, sub, icon, invert, qr, iconPos: auto|top|side|none,
  frame: none|diamond|circle|square, iconScale 50–150, textScale 40–100, align: center|start}`.
  `norm()` fills defaults (also upgrades old saved designs). `{date}` → dd.mm.yy, `{n}` → running number.
- Numbering: with `{n}`, part i of copy j gets `nStart + j·parts + i`; printing then sends one page per copy
  (`printPage(encoded_j, 1)` in a loop) and advances `nStart` afterwards. Without `{n}`: one page × qty.
- Icons: Lucide SVG → `Image` (data URL), cached per colour, preloaded black + white for printing.
- `BATT`: FPV battery presets sized to the battery face (BetaFPV LAVA II 1S: 280/320 = 54–64×10 mm,
  480 = 61×15.5, 580 = 70×15, 680 = 80×15; BT2.0 300 ≈ 64–67×10.4–11.8; 6S 1300–1500 ≈ 74–82×35–40).
  `STYLES`: generic per-part quick styles (text, icon+text, warning diamond, inverted danger, date, QR).
- The user asked for generic customisation over specific templates – keep presets few and generic
  (battery sizes are the exception).
- Saved designs: `localStorage` key `b1labels` (per browser, wrapped in try/catch). Keep this key/format
  compatible when changing the data model.

## Status (2026-12-10)
- v2 (2026-12-10): generic styles, 74 icons with search + frames, 8 layouts, FPV battery presets, numbering.
- Smoke-tested in headless Chromium (all layouts/presets/styles, no errors). Live: https://edenbn.github.io/b1-labels/
- **Not yet tested on the real printer.** First real print = the real test (alignment, density, gap detection).

## Ideas / next steps
- Verify print alignment on the real B1; add an X/Y offset setting if needed.
- More label sizes (30×15, 40×30…) via a size picker (change W/H + layouts).
- Verify that multi-page printing with different images per page works on the B1 (numbered series).
- Image upload (logo) with dithering; barcode; serial numbers (#1…#N in one print job).
- Export/import saved designs as JSON (share between PC and phone).
