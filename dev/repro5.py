import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1300,'height':900},color_scheme='dark',device_scale_factor=1); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(700)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed(); box=await el.bounding_box()
        await pg.click('#zcity'); await pg.wait_for_timeout(300)
        await pg.mouse.move(box['x']+box['width']*.5,box['y']+box['height']*.5)
        zs=[]
        for k in range(6):
            await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(35); zs.append(round(await pg.evaluate('view.z'),2))
        print('z while animating',zs)
        await pg.wait_for_timeout(700); print('final z',await pg.evaluate('view.z')); await el.screenshot(path='k1.png')
        for k in range(3): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(35)
        await pg.wait_for_timeout(800); print('final z',await pg.evaluate('view.z')); await el.screenshot(path='k2.png')
        print('errors',[e for e in errs]); await b.close()
asyncio.run(main())
