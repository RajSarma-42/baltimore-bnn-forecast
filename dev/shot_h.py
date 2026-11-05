import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        for scheme in ('light','dark'):
            pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme=scheme); pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/fonts.*/**',lambda r:r.abort())
            await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(1200)
            el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
            for name,lon,lat,z in [('canton',-76.56,39.275,14),('franklin',-76.645,39.296,13),('mid',-76.65,39.30,4)]:
                await pg.evaluate(f"view={{z:{z},cx:{lon}*KX,cy:-{lat}}};drawMap()"); await pg.wait_for_timeout(300)
                await el.screenshot(path=f'hw_{scheme}_{name}.png')
        print(errs); await b.close()
asyncio.run(main())
