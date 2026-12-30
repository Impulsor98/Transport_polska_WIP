import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,json
from shapely import wkb
F=pc.field;f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
def g(th,ty,flt,cols,b):
    return ds.dataset(f"overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}",filesystem=f,format='parquet').to_table(filter=(F('bbox','xmin')<b[1])&(F('bbox','xmax')>b[0])&(F('bbox','ymin')<b[3])&(F('bbox','ymax')>b[2])&flt,columns=cols).to_pylist()
r=g('transportation','segment',F('subtype')=='road',['names','geometry','subclass','class'],(18.68,18.84,53.42,53.52))
D={}
for q in r:
    n=(q['names'] or {}).get('primary')
    if n:D.setdefault(n,[]).append([(round(x,5),round(y,5)) for x,y,*_ in wkb.loads(q['geometry']).coords])
json.dump(D,open('gru/ulice.json','w'),ensure_ascii=False)
r=g('divisions','division',F('country')=='PL',['names','geometry','subtype'],(18.62,19.15,53.38,53.6))
for q in r:p=wkb.loads(q['geometry']).centroid;print((q['names'] or {}).get('primary'),q['subtype'],round(p.x,5),round(p.y,5),end='; ')
