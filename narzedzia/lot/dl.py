import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,pickle,time,collections as C
from functools import reduce
import operator
F=pc.field;t0=time.time()
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=infrastructure',filesystem=f,format='parquet')
q=(F('bbox','xmin')<24.3)&(F('bbox','xmin')>14)&(F('bbox','ymin')<54.95)&(F('bbox','ymax')>48.95)&(F('subtype')=='airport')
o=[];n=C.Counter()
for b in D.scanner(filter=q,columns=['subtype','class','names','geometry','source_tags'],batch_size=20000).to_batches():
    for r in b.to_pylist(): o.append((r['class'],(r['names'] or {}).get('primary'),r['geometry'],dict(r['source_tags'] or [])));n[r['class']]+=1
pickle.dump(o,open('lot.pkl','wb'));print(len(o),round(time.time()-t0),n)
