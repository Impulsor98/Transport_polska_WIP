import pickle,pyarrow.parquet as pq,collections as C
from shapely import wkb
pl,S=pickle.load(open('seg.pkl','rb'))
f=lambda g:any(21.62<p[0]<21.70 and 53.74<p[1]<53.82 for p in g)
print([ (len(s['g']),s['f'],s['g'][0],s['g'][-1]) for s in S if f(s['g'])])
for q in pq.read_table('seg.parquet',columns=['bbox','geometry','class','connectors']).to_pylist():
    if q['bbox']['xmin']<21.7 and q['bbox']['xmax']>21.55 and q['bbox']['ymin']<53.82 and q['bbox']['ymax']>53.74:
        g=wkb.loads(q['geometry']);c=list(g.coords);print(q['class'],len(c),c[0],c[-1],round(g.length,3),max(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for a,b in zip(c,c[1:])))
