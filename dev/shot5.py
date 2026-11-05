import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='light'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(900)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed(); await el.screenshot(path='h1.png')
        await pg.click('#zcity'); await pg.wait_for_timeout(300); await el.screenshot(path='h2.png')
        box=await el.bounding_box(); await pg.mouse.move(box['x']+box['width']*.5,box['y']+box['height']*.55)
        for _ in range(8): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(300); print('z',await pg.evaluate('view.z')); await el.screenshot(path='h3.png')
        pd=await b.new_page(viewport={'width':400,'height':800},color_scheme='dark'); pd.on('pageerror',lambda e:errs.append(str(e)))
        await pd.route('**/fonts.*/**',lambda r:r.abort()); await pd.goto('file://'+os.path.abspath('heatmap.html')); await pd.wait_for_timeout(900)
        await (await pd.query_selector('.mapbox')).screenshot(path='h4.png'); print('errors',errs, 'overflow',await pd.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth'))
        await b.close()
asyncio.run(main())
