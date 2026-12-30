import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,json,math
from shapely import wkb
from shapely.geometry import Point
F=pc.field
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
def g(th,ty,flt,cols):
    return ds.dataset(f"overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}",filesystem=f,format='parquet').to_table(filter=(F('bbox','xmin')<21.80)&(F('bbox','xmax')>21.70)&(F('bbox','ymin')<50.71)&(F('bbox','ymax')>50.63)&flt,columns=cols).to_pylist()
r=[(wkb.loads(q['geometry']),q['names']['primary']) for q in g('transportation','segment',(F('subtype')=='road')&F('class').isin(['motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','service']),['class','names','geometry']) if (q['names'] or {}).get('primary')]
K=math.cos(math.radians(50.7))
from shapely.affinity import scale
r=[(scale(a,K,1,origin=(0,0)),n) for a,n in r]
b=json.load(open('bs.json'));o=[]
for c,n,x,y,t in b:
    if not(21.70<x<21.80 and 50.63<y<50.71) or 'park' in c or 'rail' in c: continue
    p=Point(x*K,y);s=sorted((a.distance(p)*111320,m) for a,m in r);u=[]
    for d,m in s:
        if m not in [z[1] for z in u]:u.append((round(d),m))
        if len(u)>2:break
    o.append([c,n,x,y,u])
json.dump(o,open('bsu.json','w'),ensure_ascii=False)
for q in sorted(o,key=lambda q:(q[4][0][1],q[3])):print(q[0][:8],q[1] or '-',q[2],q[3],q[4])
