import sys, asyncio
from playwright.async_api import async_playwright
async def main(html, out, times):
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///home/claude/xmas/'+html); await pg.wait_for_timeout(1500)
        await pg.evaluate("warm()")
        for t in times:
            await pg.evaluate(f"render({t})"); await pg.screenshot(path=f"{out}_{t}.jpg", type='jpeg', quality=85)
        await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]))
