import pyarrow.parquet as pq,collections as C,pickle
from shapely import wkb
t=pq.read_table('seg.parquet',columns=['class','rail_flags','bbox','names','version','geometry']).to_pylist()
for nm,x,y in [('Łeba',17.60,54.70),('Szklarska',15.56,50.84),('Wyszków',21.45,52.62),('Kościerzyna-Som',18.1,54.22),('Krosno',21.85,49.64),('Mikołajki',21.6,53.78),('Złotoryja',15.98,51.15),('Syców',17.72,51.31)]:
    r=[(q['class'],[v for f in q['rail_flags'] or [] for v in f['values'] or []],len(wkb.loads(q['geometry']).coords)) for q in t if q['bbox']['xmin']<x+.05 and q['bbox']['xmax']>x-.05 and q['bbox']['ymin']<y+.04 and q['bbox']['ymax']>y-.04]
    print(nm,len(r),r[:4])
