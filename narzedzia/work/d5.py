import pickle,math,pyarrow.parquet as pq
from shapely import wkb
_,S=pickle.load(open('seg.pkl','rb'))
t=pq.read_table('seg.parquet',columns=['geometry','class','rail_flags','sources']).to_pylist()
raw=[(x['class'],list(wkb.loads(x['geometry']).coords),x['sources'][0].get('record_id')) for x in t]
for n,x,y in [('Leszczydół',21.4695,52.6463),('Pasieki',21.5605,52.854),('Besko',21.9562,49.5905),('Skorzewo',17.981,54.1658),('Krzeszna',18.0829,54.2338),('Górzyniec',15.5676,50.8602),('Bytów',17.49,54.17)]:
    d=lambda p:math.hypot((p[0]-x)*68.5,(p[1]-y)*111.3)
    for lab,L in(('raw',raw),('pkl',[(s['c'],s['g'],s['src']) for s in S])):
        r=sorted((min(map(d,g)),c,len(g),i) for c,g,i in L)[:3];print(n,lab,[(round(a,2),*b) for a,*b in r])
