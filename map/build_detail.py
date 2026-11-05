import os
import rdata, json, math, numpy as np
from pyproj import Transformer
from shapely.geometry import LineString, Polygon, MultiPolygon
T=Transformer.from_crs(2804,4326,always_xy=True)
KX=math.cos(math.radians(39.3)); base=os.environ.get('MAPBALTIMORE_DATA','mapbaltimore/data/')
ld=lambda n:list(rdata.read_rda(base+n+'.rda').values())[0]
def enc(coords):
    a=np.array(coords); lon,lat=T.transform(a[:,0],a[:,1])
    xs=np.round(np.array(lon)*KX*1e5).astype(int); ys=np.round(-np.array(lat)*1e5).astype(int)
    out=[int(xs[0]),int(ys[0])]
    for i in range(1,len(xs)): out+= [int(xs[i]-xs[i-1]),int(ys[i]-ys[i-1])]
    return out
s=ld('streets'); L={'f':[],'a':[],'c':[],'l':[],'y':[]}
for _,r in s.iterrows():
    sub=r.subtype_label if isinstance(r.subtype_label,str) else ""; cl=r.sha_class_label if isinstance(r.sha_class_label,str) else ""
    if sub in ('Fictitious Centerline Segment','Tunnel') : continue
    if sub=='Alley': k='y'
    elif cl in ('Freeway and Expressway','Interstate and Principal Arterial') or sub in('Limited Access','Ramp'): k='f'
    elif cl in ('Other Principal Arterial Street','Minor Arterial Street'): k='a'
    elif cl=='Collector Street': k='c'
    else: k='l'
    for g in r.geometry:
        g=np.asarray(g)
        if len(g)<2: continue
        ls=LineString(g).simplify(2.5 if k!='y' else 4)
        if ls.length<(8 if k!='y' else 15): continue
        L[k].append(enc(list(ls.coords)))
print({k:len(v) for k,v in L.items()})
def polys(df,tol,minarea,keep=None):
    out=[]
    for _,r in df.iterrows():
        gs=r.geometry
        # geometry: list of rings arrays (polygon) or list of polygons
        stack=[gs]
        def walk(o):
            if isinstance(o,np.ndarray): yield [o]
            elif isinstance(o,list):
                if o and isinstance(o[0],np.ndarray): yield o
                else:
                    for q in o: yield from walk(q)
        for rings in walk(gs):
            try:
                p=Polygon(rings[0],[h for h in rings[1:] if len(h)>=4]).buffer(0)
            except Exception: continue
            if p.is_empty or p.area<minarea: continue
            p=p.simplify(tol)
            for q in (p.geoms if hasattr(p,'geoms') else [p]):
                if q.is_empty or q.area<minarea: continue
                rs=[enc(list(q.exterior.coords))]+[enc(list(h.coords)) for h in q.interiors if Polygon(h).area>minarea]
                out.append(rs)
    return out
W=polys(ld('baltimore_water'),3,150)
P=polys(ld('parks'),4,400)
print(len(W),len(P))
json.dump({'st':L,'water':W,'parks':P},open('detail.json','w'),separators=(',',':'))
import os;print(os.path.getsize('detail.json')/1e6,'MB')
