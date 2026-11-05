import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1000,'height':800},color_scheme='dark',device_scale_factor=2)
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(700)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
        await pg.set_viewport_size({'width':1400,'height':800}); await pg.wait_for_timeout(600)   # window gets wider after load
        info=await pg.evaluate('''()=>{const r=e=>{const b=document.querySelector(e).getBoundingClientRect();return [Math.round(b.width),Math.round(b.height)]};
          return {box:r('.mapbox'),map:r('#map'),ov:r('#ov'),heat:r('#heat'),vb:document.querySelector('#map').getAttribute('viewBox'),cw:document.querySelector('#heat').width}}''')
        print(info)
        box=await el.bounding_box()
        await pg.mouse.move(box['x']+box['width']*.3,box['y']+box['height']*.6)
        for _ in range(9): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(400); print('z',await pg.evaluate('view.z'))
        await el.screenshot(path='r1.png'); await b.close()
asyncio.run(main())
