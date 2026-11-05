import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='dark'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(800)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed(); bx=await el.bounding_box()
        # drag hard across the map, including past its edges, and double/triple click
        await pg.mouse.move(bx['x']+100,bx['y']+100); await pg.mouse.down(); await pg.mouse.move(bx['x']+bx['width']+300,bx['y']+bx['height']+200,steps=15); await pg.mouse.up()
        await pg.mouse.dblclick(bx['x']+bx['width']-30,bx['y']+110); await pg.mouse.click(bx['x']+bx['width']-30,bx['y']+110,click_count=3)
        await pg.keyboard.press('Control+a'); await pg.wait_for_timeout(300)
        print('selection:',repr(await pg.evaluate('getSelection().toString()')[:0] if False else await pg.evaluate("getSelection().toString().length")))
        await el.screenshot(path='drag.png'); print(errs); await b.close()
asyncio.run(main())
