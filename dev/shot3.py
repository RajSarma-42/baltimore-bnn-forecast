import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='light'); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(800)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
        await el.screenshot(path='map_default.png')
        # zoom into the city core
        await pg.click('#zcity')
        await pg.wait_for_timeout(300); await el.screenshot(path='map_zoom.png')
        pd=await b.new_page(viewport={'width':400,'height':800},color_scheme='dark'); pd.on('pageerror',lambda e:errs.append(str(e)))
        await pd.route('**/fonts.*/**',lambda r:r.abort())
        await pd.goto('file://'+os.path.abspath('heatmap.html')); await pd.wait_for_timeout(800)
        el=await pd.query_selector('.mapbox'); await el.screenshot(path='map_dark.png')
        print('errors',errs, 'overflow', await pd.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth'))
        await b.close()
asyncio.run(main())
