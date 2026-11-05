import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (760,1300):
            pg=await b.new_page(viewport={'width':w,'height':900},color_scheme='dark',device_scale_factor=1)
            await pg.route('**/fonts.*/**',lambda r:r.abort())
            await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(700)
            el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
            await pg.evaluate("mapInit=true; view={z:6.5,cx:-76.6*KX,cy:-39.335}; drawMap()")
            await pg.wait_for_timeout(500)
            print(w, await pg.evaluate("[document.querySelector('.mapbox').getBoundingClientRect().width, document.querySelector('#map').getAttribute('viewBox'), document.querySelector('#heat').width]"))
            await el.screenshot(path=f'z{w}.png')
        await b.close()
asyncio.run(main())
