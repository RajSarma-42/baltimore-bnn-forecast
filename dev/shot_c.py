import asyncio, os, time
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        pg=await b.new_page(viewport={'width':1200,'height':900},color_scheme='light'); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/fonts.*/**',lambda r:r.abort())
        await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(1200)
        el=await pg.query_selector('.mapbox'); await el.scroll_into_view_if_needed()
        for name,lon,lat,z in [('towson',-76.60,39.40,9),('catonsville',-76.74,39.27,8),('wide',-76.65,39.30,3.2),('howard',-76.85,39.20,8)]:
            await pg.evaluate(f"view={{z:{z},cx:{lon}*KX,cy:-{lat}}};drawMap()"); await pg.wait_for_timeout(300)
            t=await pg.evaluate("(()=>{const t=performance.now();for(let i=0;i<5;i++)drawMap();return (performance.now()-t)/5})()")
            print(name,'ms',round(t)); await el.screenshot(path=f'c_{name}.png')
        print(errs); await b.close()
asyncio.run(main())
