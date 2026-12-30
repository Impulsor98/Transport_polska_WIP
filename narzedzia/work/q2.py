import pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.fs as fs, json,os
from shapely import wkb
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
F=pc.field
t=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division",filesystem=f,format='parquet').to_table(filter=(F('country')=='PL')&(F('subtype')=='locality'),columns=['names','population','geometry','class']).to_pylist()
r=[(x['names']['primary'],x['population'],x['class'],*wkb.loads(x['geometry']).coords[0][:2]) for x in t if x['population'] or x['class'] in('city','town')]
json.dump(r,open('pop.json','w'));print(len(r),sorted(r,key=lambda x:-(x[1] or 0))[:5])
