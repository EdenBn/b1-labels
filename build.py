#!/usr/bin/env python3
"""Build index.html (single self-contained file) from src/ + vendor/."""
from pathlib import Path
root = Path(__file__).parent
src = (root / "src/app.html").read_text(encoding="utf-8")
def lib(name):
    return (root / "vendor" / name).read_text(encoding="utf-8").replace("</script", "<\\/script")
out = (src.replace("/*NIIMBLUELIB*/", lib("niimbluelib.min.js") + "\n")
          .replace("/*QRCODE*/", lib("qrcode.js") + "\n")
          .replace("/*ICONS*/", lib("icons.json"))
          .replace("<!--GUIDE-->", (root / "src/guide.html").read_text(encoding="utf-8")))
for mark in ("/*NIIMBLUELIB*/", "/*QRCODE*/", "/*ICONS*/", "<!--GUIDE-->"):
    assert mark not in out, mark
(root / "index.html").write_text(out, encoding="utf-8")
print(f"index.html: {len(out):,} bytes")
