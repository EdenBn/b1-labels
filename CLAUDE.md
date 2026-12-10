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
- `src/app.html` – **edit this**: all UI, CSS, templates, rendering and print logic (one IIFE).
- `vendor/` – `niimbluelib.min.js` (@mmote/niimbluelib 0.50.0, MIT – the protocol engine from NiimBlue),
  `qrcode.js` (qrcode-generator 2.0.4, MIT). See `vendor/README.md`.
- `build.py` – inlines vendor libs into `src/app.html` → **`index.html`** (the deliverable; do not hand-edit).
- `tools/smoke_test.py` – headless Chromium: loads index.html, applies every template, fails on JS errors,
  writes screenshots to `tools/out/` (git-ignored).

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
- Layouts: `one`, `two`, `three` (side by side, part 1 on the right – RTL), `rows` (2 rows).
  Wide parts (w ≥ 1.5·h) draw icon/QR beside the text, narrow parts stack it.
- Part = `{type: 'text'|'qr', title, sub, icon, invert, qr}`. `{date}` → today's date (dd.mm.yy).
- Icons: 24×24 stroke paths in `ICONS` (drawn with Path2D). Templates: `TEMPLATES` by category.
- Saved designs: `localStorage` key `b1labels` (per browser, wrapped in try/catch). Keep this key/format
  compatible when changing the data model.

## Status (2026-12-10)
- Built and smoke-tested in headless Chromium (16 templates, no errors).
- **Not yet tested on the real printer.** First real print = the real test (alignment, density, gap detection).

## Ideas / next steps
- Verify print alignment on the real B1; add an X/Y offset setting if needed.
- More label sizes (30×15, 40×30…) via a size picker (change W/H + layouts).
- Image upload (logo) with dithering; barcode; serial numbers (#1…#N in one print job).
- Export/import saved designs as JSON (share between PC and phone).
