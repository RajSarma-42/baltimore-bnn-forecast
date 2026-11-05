import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='light'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(800)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed(); await el.screenshot(path='m1.png')
        box=await el.bounding_box(); await pg.mouse.move(box['x']+box['width']*.45,box['y']+box['height']*.55)
        for _ in range(3): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(60)   # three normal wheel ticks
        print('zoom after 3 ticks:', await pg.evaluate('view.z'))
        await el.screenshot(path='m2.png')
        pd=await b.new_page(viewport={'width':400,'height':800},color_scheme='dark'); pd.on('pageerror',lambda e:errs.append(str(e)))
        await pd.route('**/fonts.*/**',lambda r:r.abort()); await pd.goto('file://'+os.path.abspath('heatmap.html')); await pd.wait_for_timeout(800)
        await (await pd.query_selector('.mapbox')).screenshot(path='m3.png'); print('errors',errs)
        await b.close()
asyncio.run(main())
