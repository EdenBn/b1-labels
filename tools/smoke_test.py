#!/usr/bin/env python3
"""Headless smoke test: loads index.html, applies every template, fails on JS errors.
Writes screenshots to tools/out/. Needs: pip install playwright && playwright install chromium"""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "tools/out"; OUT.mkdir(exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 412, "height": 1400})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto((ROOT / "index.html").as_uri())
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=str(OUT / "page.png"), full_page=True)
        cats = await pg.locator("#cats button").all()
        n = 0
        for c in cats:
            await c.click()
            for t in await pg.locator("#tpls button").all():
                await t.click(); n += 1
                await pg.locator("#preview").screenshot(path=str(OUT / f"tpl_{n:02d}.png"))
        await b.close()
        print(f"templates rendered: {n}; errors: {errs}")
        sys.exit(1 if errs else 0)
asyncio.run(main())
