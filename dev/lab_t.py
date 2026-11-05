import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1000,'height':900},color_scheme='dark'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(800)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed(); await pg.click('#zcity'); await pg.wait_for_timeout(500)
        await el.screenshot(path='l0.png')
        bx=await el.bounding_box(); await pg.mouse.move(bx['x']+bx['width']*.4,bx['y']+bx['height']*.55)
        for _ in range(4): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(80)
        await pg.wait_for_timeout(700); await el.screenshot(path='l1.png'); print(errs); await b.close()
asyncio.run(main())
