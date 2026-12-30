import pyarrow.dataset as ds,pyarrow.fs as fs,os,math,pickle,time
from shapely import wkb
import pyarrow.compute as pc
F=pc.field;KX=111.32*math.cos(math.radians(52));t0=time.time()
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division",filesystem=f,format='parquet')
t=D.to_table(filter=(F('country')=='PL')&(F('subtype')=='locality')&F('class').isin(['city','town']),columns=['names','class','population','geometry'])
o=[]
for r in t.to_pylist():
    p=wkb.loads(r['geometry']);o.append((r['names']['primary'],r['class'],r['population'] or 0,(p.x-19.3)*KX,-(p.y-52)*111.32))
pickle.dump(o,open('miasta.pkl','wb'));print(len(o),round(time.time()-t0),sorted(o,key=lambda q:-q[2])[:3],sum(not q[2] for q in o),[q for q in o if q[0] in('Mrągowo','Biskupiec')])
