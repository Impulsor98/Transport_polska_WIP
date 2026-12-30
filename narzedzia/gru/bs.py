import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,json
from shapely import wkb
F=pc.field
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
def g(th,ty,flt,cols):
    return ds.dataset(f"overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}",filesystem=f,format='parquet').to_table(filter=(F('bbox','xmin')<19.02)&(F('bbox','xmax')>18.62)&(F('bbox','ymin')<53.60)&(F('bbox','ymax')>53.38)&flt,columns=cols).to_pylist()
r=g('base','infrastructure',F('subtype')=='transit',['class','names','geometry','source_tags'])
o=[]
for q in r:
    p=wkb.loads(q['geometry']).centroid;o.append([q['class'],(q['names'] or {}).get('primary'),round(p.x,5),round(p.y,5),dict(q['source_tags'] or [])])
json.dump(o,open('../gru/bs.json','w'),ensure_ascii=False)
from collections import Counter
print(Counter(x[0] for x in o))
for x in sorted(o,key=lambda x:str(x[1])):
    if 'bus' in x[0] or 'stop' in x[0] or 'platform' in x[0]:print(x[0],x[1],x[2],x[3],{k:v for k,v in x[4].items() if k in('ref','direction','operator','local_ref','route_ref','shelter')})
