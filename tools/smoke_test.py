#!/usr/bin/env python3
"""Headless smoke test: loads index.html, clicks every layout, battery preset, template and part style,
searches icons; fails on JS errors. Screenshots go to tools/out/.
Needs: pip install playwright && playwright install chromium"""
import asyncio, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")  # Hebrew in the summary line on a Windows console
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "tools/out"; OUT.mkdir(exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 412, "height": 1800})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto((ROOT / "index.html").as_uri())
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=str(OUT / "page.png"), full_page=True)
        shots = 0
        async def snap(name):
            nonlocal shots
            await pg.wait_for_timeout(150); shots += 1
            await pg.locator("#preview").screenshot(path=str(OUT / f"{shots:02d}_{name}.png"))
        for i, btn in enumerate(await pg.locator("#layouts button").all()):
            await btn.click(); await snap(f"layout{i}")
        for i, btn in enumerate(await pg.locator("#batt button").all()):
            await btn.click(); await snap(f"batt{i}")
        for i, btn in enumerate(await pg.locator("#tmpl button").all()):
            await btn.click(); await snap(f"tmpl{i}")
        await pg.locator("#layouts button").first.click()
        for i, btn in enumerate(await pg.locator("#styles button").all()):
            await btn.click(); await snap(f"style{i}")
        await pg.click("#typeText")
        await pg.fill("#iconSearch", "סכנה")
        n = await pg.locator("#icons button").count()
        await b.close()
        print(f"previews: {shots}; icons found for 'סכנה': {n}; errors: {errs}")
        sys.exit(1 if errs or n == 0 else 0)
asyncio.run(main())
