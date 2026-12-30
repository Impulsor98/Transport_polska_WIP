import pickle,pyarrow.parquet as pq,shapely
from shapely import wkb
pl,S=pickle.load(open('seg.pkl','rb'));B=pl.buffer(.02);print(len(S),pl.geom_type,pl.is_valid,pl.area,len(shapely.get_parts(pl)),B.is_valid)
t=pq.read_table('seg.parquet',columns=['bbox','geometry','class','rail_flags','sources']).to_pylist();print('wszystkie',len(t))
ids={s['src'] for s in S}
n=0
for q in t:
    b=q['bbox']
    if 21.3<b['xmin']<22 and 53.74<b['ymin']<53.82:
        g=wkb.loads(q['geometry']);co=shapely.get_coordinates(g);r=q['sources'][0].get('record_id')
        if len(co)>100: print(q['class'],len(co),r,r in ids,shapely.contains_xy(B,co[:,0],co[:,1]).sum())
f=[s for s in S if any(21.55<p[0]<21.95 and 53.74<p[1]<53.83 for p in s['g'])];print(len(f),[(s['c'],len(s['g']),s['f']) for s in f][:10])
