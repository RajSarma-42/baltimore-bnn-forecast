import shapefile, json, math, numpy as np
from shapely.geometry import LineString
KX=math.cos(math.radians(39.3))
D=json.load(open('detail.json'))
if 'tiger_done' in D: raise SystemExit('already merged')
def enc(lon,lat):
    xs=np.round(np.array(lon)*KX*1e5).astype(int); ys=np.round(-np.array(lat)*1e5).astype(int)
    out=[int(xs[0]),int(ys[0])]
    for i in range(1,len(xs)): out+=[int(xs[i]-xs[i-1]),int(ys[i]-ys[i-1])]
    return out
cnt={k:0 for k in 'facly'}
for c in ('24003','24005','24027'):
    r=shapefile.Reader(f'tiger/tl_2023_{c}_roads')
    for sr in r.shapeRecords():
        m=sr.record['MTFCC']; rt=sr.record['RTTYP'] or ''
        if m=='S1100':k='f'
        elif m=='S1630':k='a'
        elif m=='S1200':k='a' if rt in('I','U','S') else 'c'
        elif m=='S1640':k='c'
        elif m=='S1400':k='l'
        elif m=='S1730':k='y'
        else: continue
        sh=sr.shape; pts=sh.points; parts=list(sh.parts)+[len(pts)]
        for i in range(len(parts)-1):
            seg=pts[parts[i]:parts[i+1]]
            if len(seg)<2: continue
            ls=LineString(seg).simplify(0.000024)
            if ls.length<(0.00007 if k!='y' else 0.00013): continue
            xy=np.array(ls.coords); D['st'][k].append(enc(xy[:,0],xy[:,1])); cnt[k]+=1
print(cnt,{k:len(v) for k,v in D['st'].items()})
D['tiger_done']=1
json.dump(D,open('detail.json','w'),separators=(',',':'))
import os;print(os.path.getsize('detail.json')/1e6,'MB')
