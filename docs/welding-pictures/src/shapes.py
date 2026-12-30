import ezdxf,glob,json,re
from ezdxf import path
from shapely.geometry import LineString,Polygon
from shapely.ops import linemerge,unary_union,polygonize
D='/mnt/project-files/scs-batch2-combined-dec21/'
want={'plug':'BX-T2*','lam1':'CH-101 lam1*','lam2':'CH-101 lam2*','lam3':'CH-101 lam3*','pad':'CH-102*','hub':'CH-113*','gus':'CH-114*','rs':'RS*','bxa':'BX-A*'}
out={}
for k,g in want.items():
    f=glob.glob(D+g)[0]; doc=ezdxf.readfile(f); ls=[]
    for e in doc.modelspace():
        try: p=path.make_path(e)
        except Exception as x: continue
        pts=[(v.x,v.y) for v in p.flattening(0.0008)]
        pts=[(round(a,4),round(b,4)) for a,b in pts]
        if len(pts)>1: ls.append(LineString(pts))
    polys=list(polygonize(unary_union(ls)))
    m=max(polys,key=lambda p:Polygon(p.exterior).area)
    b=m.bounds
    out[k]={'o':list(m.exterior.coords),'h':[list(i.coords) for i in m.interiors]}
    print(k,f.split('/')[-1][:40],[round(x,3) for x in b],'holes',len(m.interiors),'units',doc.units)
json.dump(out,open('/tmp/x/fig/shapes.json','w'))
