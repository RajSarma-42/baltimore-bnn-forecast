"""Assemble the interactive page: template.html + heat_data.json + basemap.json + detail.json -> ../docs/index.html
Run from the repo root:  python map/build_page.py"""
t = open('map/template.html', encoding='utf-8').read()
out = (t.replace('__DATA__', open('map/heat_data.json').read())
        .replace('__BASE__', open('map/basemap.json').read())
        .replace('__DETAIL__', open('map/detail.json').read()))
open('docs/index.html', 'w', encoding='utf-8').write(out)
print('wrote docs/index.html', len(out) // 1000, 'KB')
