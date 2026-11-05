import asyncio, re, os, plotly
from playwright.async_api import async_playwright
f=os.path.join(os.path.dirname(plotly.__file__),'package_data','plotly.min.js')
html=open('heatmap.html').read()
lib=open(f).read(); html=re.sub(r'<script src="https://cdnjs[^"]*"></script>',lambda m:'<script>'+lib+'</script>',html)
html=re.sub(r'<link rel="stylesheet"[^>]*>','',html)
open('preview.html','w').write('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">'+html)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,vp,scheme in [('desk_light',{'width':1200,'height':900},'light'),('phone_dark',{'width':400,'height':800},'dark')]:
            pg=await b.new_page(viewport=vp,color_scheme=scheme)
            errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
            await pg.goto('file://'+os.path.abspath('preview.html')); await pg.wait_for_timeout(1500)
            ov=await pg.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth')
            print(name,'overflow-x:',ov,'errors:',errs)
            await pg.screenshot(path=name+'.png',full_page=True)
        await b.close()
asyncio.run(main())
