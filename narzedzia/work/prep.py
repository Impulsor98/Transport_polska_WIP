import pyarrow.parquet as pq,json,pickle,math,collections as C
from shapely import wkb
from shapely.ops import unary_union
pl=[wkb.loads(x['geometry']) for x in pq.read_table('pl.parquet').to_pylist() if x['subtype']=='country' and x['class']=='land'][0]
from shapely.prepared import prep
import shapely
B_=pl.buffer(0.02);shapely.prepare(B_)
S=[]
for x in pq.read_table('seg.parquet',columns=['class','names','rail_flags','connectors','geometry','sources']).to_pylist():
    if x['class'] in('tram','subway','monorail','funicular'): continue
    g=wkb.loads(x['geometry'])
    co=shapely.get_coordinates(g)
    if not shapely.contains_xy(B_,co[:,0],co[:,1]).any(): continue
    f=set(v for r in x['rail_flags'] or [] for v in r['values'] or [])
    S.append(dict(c=x['class'],n=(x['names'] or {}).get('primary'),f=f,g=list(g.coords),k=[(c['connector_id'],c['at']) for c in x['connectors'] or []],src=x['sources'][0].get('record_id')))
pickle.dump((pl,S),open('seg.pkl','wb'));print(len(S),S[0]['src'])
