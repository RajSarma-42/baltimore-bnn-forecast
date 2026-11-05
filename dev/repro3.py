import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        for name,w,dpr,scheme,z in [('a',1300,2,'dark',6.5),('b',760,2,'dark',12),('c',1300,1,'light',1),('d',1300,2,'light',30)]:
            pg=await b.new_page(viewport={'width':w,'height':900},color_scheme=scheme,device_scale_factor=dpr); pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route('**/fonts.*/**',lambda r:r.abort())
            await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(700)
            el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
            await pg.evaluate(f"mapInit=true; view={{z:{z},cx:-76.6*KX,cy:-39.335}}; drawMap()")
            await pg.set_viewport_size({'width':w+150,'height':900}); await pg.wait_for_timeout(700)   # resize after the fact
            await el.screenshot(path=f'f{name}.png')
        print('errors',errs); await b.close()
asyncio.run(main())
