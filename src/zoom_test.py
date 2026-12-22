import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        await pg.goto("file:///workspace/eg-housing/web/index.html")
        await pg.evaluate("document.documentElement.style.zoom='1.5'")
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path="/workspace/eg-housing/web/zoom_test.png")
        print(await pg.evaluate("document.body.scrollHeight"))
        await b.close()


asyncio.run(main())
