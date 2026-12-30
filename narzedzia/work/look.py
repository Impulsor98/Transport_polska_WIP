import pyarrow.parquet as pq,collections as C,shapely
from shapely import wkb
s=pq.read_table('seg.parquet').to_pylist()
print(C.Counter(x['class'] for x in s)); print(C.Counter(x['subclass'] for x in s))
fl=C.Counter()
for x in s:
    for r in x['rail_flags'] or []:
        for v in r['values'] or []: fl[v]+=1
print(fl)
print('routes',sum(bool(x['routes']) for x in s))
r=[x for x in s if x['routes']][:3]
for x in r: print(x['names'] and x['names']['primary'],x['routes'],x['rail_flags'])
print(C.Counter((x['names'] or {}).get('primary') for x in s).most_common(40))
p=pq.read_table('pl.parquet').to_pylist()
for x in p: print(x['subtype'],x['class'],x['names']['primary'],len(x['geometry']))
t=pq.read_table('sta.parquet',columns=['class','names','source_tags','wikidata','geometry','level'])
print(C.Counter(t['class'].to_pylist()).most_common(40))
import pyarrow.compute as pc
q=t.filter(pc.is_in(t['class'],pc.field('x') if 0 else __import__('pyarrow').array(['railway_station','railway_halt']))).to_pylist()
for x in q[:4]: print(x['class'],x['names'],x['source_tags'])
print(C.Counter(k for x in q for k,_ in (x['source_tags'] or [])).most_common(50))
