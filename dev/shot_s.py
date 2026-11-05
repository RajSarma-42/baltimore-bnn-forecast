import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':1500},color_scheme='light'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(1000)
        for h in (1,12):
            await pg.evaluate(f"st.h={h};st.sc='shared';render()"); await pg.wait_for_timeout(300)
            el=await pg.query_selector('.mapbox'); await el.screenshot(path=f's_shared_{h}.png')
            print(h,await pg.evaluate("domMap('mae')"),await pg.evaluate("domHeat('mae')"),await pg.inner_text('#mapLegend'))
        await pg.evaluate("st.h=1;st.sc='fit';render()"); print('fit',await pg.evaluate("domMap('mae')"))
        await pg.screenshot(path='s_page.png',full_page=False); print(errs); await b.close()
asyncio.run(main())
