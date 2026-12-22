"""Record the two screen clips with Playwright (webm); ffmpeg converts to mp4 and GIF."""
import asyncio
import os

VID = "/workspace/eg-housing/video"
os.makedirs(VID, exist_ok=True)


async def slow_scroll(page, dy, steps=16, delay=0.06):
    for _ in range(steps):
        await page.mouse.wheel(0, dy / steps)
        await page.wait_for_timeout(int(delay * 1000))


async def record_dashboard(p):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=2,
                              record_video_dir=VID, record_video_size={"width": 1920, "height": 1080})
    pg = await ctx.new_page()
    await pg.goto("file:///workspace/eg-housing/web/index.html")
    await pg.evaluate("document.documentElement.style.zoom='1.5'")
    await pg.wait_for_timeout(4500)      # loads and draws
    await pg.wait_for_timeout(6000)      # hold on the headline numbers

    for label in ("Sheikh Zayed Compounds", "Hyde Park"):
        await pg.click(f"button.chip:has-text('{label}')")
        await pg.wait_for_timeout(2000)
    await pg.wait_for_timeout(4500)

    box = await pg.locator("#sizeMax").bounding_box()
    await pg.mouse.move(box["x"] + box["width"] - 4, box["y"] + box["height"] / 2)
    await pg.mouse.down()
    for i in range(10):
        await pg.mouse.move(box["x"] + box["width"] - 4 - i * (box["width"] * 0.055), box["y"] + box["height"] / 2)
        await pg.wait_for_timeout(130)
    await pg.mouse.up()
    await pg.wait_for_timeout(4500)

    await slow_scroll(pg, 700, 18, 0.07)
    await pg.wait_for_timeout(4500)
    await slow_scroll(pg, 700, 18, 0.07)
    await pg.wait_for_timeout(4500)
    await slow_scroll(pg, 700, 18, 0.07)
    await pg.wait_for_timeout(4000)

    await pg.select_option("#estArea", index=2)
    await pg.wait_for_timeout(2000)
    await pg.fill("#estSize", "180")
    await pg.wait_for_timeout(2000)
    await pg.select_option("#estComp", "1")
    await pg.wait_for_timeout(5000)
    await slow_scroll(pg, 400, 14, 0.07)
    await pg.wait_for_timeout(3500)
    await ctx.close()
    await b.close()


async def record_results(p):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=2,
                              record_video_dir=VID, record_video_size={"width": 1920, "height": 1080})
    pg = await ctx.new_page()
    await pg.goto("file:///workspace/eg-housing/web/results.html")
    await pg.evaluate("document.documentElement.style.zoom='1.6'")
    await pg.wait_for_timeout(7000)
    for _ in range(6):
        await slow_scroll(pg, 420, 22, 0.08)
        await pg.wait_for_timeout(3200)
    await pg.wait_for_timeout(5500)
    await ctx.close()
    await b.close()


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        await record_dashboard(p)
        await record_results(p)


asyncio.run(main())
print("videos:", sorted(os.listdir(VID)))
