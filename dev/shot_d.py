import asyncio, os, time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='light'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(900)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
        await pg.click('#zcity'); await pg.wait_for_timeout(400)
        box=await el.bounding_box(); await pg.mouse.move(box['x']+box['width']*.5,box['y']+box['height']*.5)
        for i,n in enumerate([0,5,6,8]):
            for _ in range(n): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(60)
            await pg.wait_for_timeout(700); print('z',await pg.evaluate('view.z'))
            t=time.time(); await pg.evaluate('drawMap()'); print('draw ms',(time.time()-t)*1000)
            await el.screenshot(path=f'd{i}.png')
        print(errs); await b.close()
asyncio.run(main())
