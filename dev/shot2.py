import asyncio, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,vp,scheme in [('d_light',{'width':1200,'height':900},'light'),('p_dark',{'width':400,'height':800},'dark')]:
            pg=await b.new_page(viewport=vp,color_scheme=scheme); errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
            await pg.route('**/fonts.*/**',lambda r:r.abort())
            await pg.goto('file://'+os.path.abspath('heatmap.html')); await pg.wait_for_timeout(800)
            ov=await pg.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth')
            n=await pg.evaluate('[document.querySelectorAll("#hm .c").length, document.querySelectorAll("#map circle").length]')
            print(name,'overflow:',ov,'cells/dots:',n,'errors:',errs)
            if name=='d_light':
                await pg.click('#hSeg button:nth-child(4)'); await pg.click('#mSeg button:nth-child(3)')
                for _ in range(4): await pg.click('#zin')
                await pg.wait_for_timeout(300)
            await pg.screenshot(path=name+'.png',full_page=True)
        await b.close()
asyncio.run(main())
