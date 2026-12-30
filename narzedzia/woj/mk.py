import json,math,shapely
from shapely.geometry import shape
KX=111.32*math.cos(math.radians(52))
F=json.load(open('g.json'))['features'];print(F[0]['properties'])
g=[shapely.transform(shape(f['geometry']),lambda a:__import__('numpy').column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32])).buffer(0) for f in F]
print('pow',round(sum(x.area for x in g)))
s=shapely.coverage_simplify(g,.25) # sąsiednie granice zostają wspólne
out=[]
for f,p in zip(F,s):
    P=[q for q in (p.geoms if p.geom_type=='MultiPolygon' else [p]) if q.area>1];r=[]
    for q in P:
        for ring in [q.exterior,*[i for i in q.interiors if i.length>5]]:
            c=[(round(x*100),round(y*100)) for x,y in ring.coords[:-1]];d=list(c[0]);
            for a,b in zip(c,c[1:]):d+=[b[0]-a[0],b[1]-a[1]]
            r.append(d)
    out.append([f['properties'].get('nazwa'),r])
out.sort(key=lambda o:o[0].translate(str.maketrans('łśóęąćńżź','lsoeacnzz')))
t='// Granice województw: Główny Urząd Geodezji i Kartografii, Państwowy Rejestr Granic, uproszczone. Pierścienie: przyrosty x,y w setnych km.\nself.WOJ='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n'
open('/home/user/mapa-kolejowa/woj.js','w').write(t);print(len(t),[(o[0],len(o[1])) for o in out])
