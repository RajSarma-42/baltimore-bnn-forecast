import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        for name,w,dpr,scheme,z,cx,cy in [('a',1300,2,'dark',9,-76.6,-39.325),('b',1300,1,'light',1,None,None),('c',700,2,'dark',5,-76.6,-39.31)]:
            pg=await b.new_page(viewport={'width':w,'height':900},color_scheme=scheme,device_scale_factor=dpr); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
            await pg.route('**/fonts.*/**',lambda r:r.abort())
            await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(700)
            el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
            if cx is not None: await pg.evaluate(f"mapInit=true; view={{z:{z},cx:{cx}*KX,cy:{cy}}}; drawMap()")
            await pg.wait_for_timeout(400)
            box=await el.bounding_box()
            # real wheel zoom in then hover a station
            await pg.mouse.move(box['x']+box['width']*.5,box['y']+box['height']*.5)
            for _ in range(2): await pg.mouse.wheel(0,-100); await pg.wait_for_timeout(60)
            await pg.wait_for_timeout(300)
            d=await pg.evaluate("(()=>{const ds=$('ov')._dots.filter(d=>d.on);return ds.length?[ds[0].x,ds[0].y]:null})()")
            if d:
                await pg.mouse.move(box['x']+d[0],box['y']+d[1]); await pg.wait_for_timeout(200)
                print(name,'tooltip:',await pg.evaluate("document.getElementById('tip').style.display+' '+document.getElementById('tip').innerText.replace(/\\n/g,' | ')"))
            await el.screenshot(path=f'g{name}.png')
        print('errors',errs); await b.close()
asyncio.run(main())
