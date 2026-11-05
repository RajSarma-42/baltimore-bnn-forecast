import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':1500}); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(1000)
        print('scSeg present:',await pg.evaluate("!!document.getElementById('scSeg')"),'sc:',await pg.evaluate("st.sc"))
        for h in (1,12):
            await pg.evaluate(f"st.h={h};render()"); await pg.wait_for_timeout(200)
            print(h,await pg.evaluate("domMap('mae')"),(await pg.inner_text('#mapLegend')).replace('\n',' '))
        await (await pg.query_selector('.mapbox')).screenshot(path='final12.png'); print(errs); await b.close()
asyncio.run(main())
