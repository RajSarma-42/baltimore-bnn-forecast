import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':1500},color_scheme='light'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(1000)
        for h in (1,3,12):
            await pg.evaluate(f"st.h={h};st.sc='shared';st.m='mae';render()"); await pg.wait_for_timeout(300)
            await (await pg.query_selector('.mapbox')).screenshot(path=f't_map_{h}.png')
            await (await pg.query_selector('#mapLegend')).screenshot(path=f't_leg_{h}.png')
            await (await pg.query_selector('#hm')).screenshot(path=f't_hm_{h}.png')
        for m in ('coverage','width'):
            await pg.evaluate(f"st.h=6;st.m='{m}';render()"); await pg.wait_for_timeout(200); print(m,await pg.inner_text('#mapLegend'))
        print(errs); await b.close()
asyncio.run(main())
