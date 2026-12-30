import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,math,pickle,time,concurrent.futures as CF
from shapely import wkb
KX=111.32*math.cos(math.radians(52));F=pc.field;t0=time.time()
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment",filesystem=f,format='parquet')
def q(b):
    x0,y0,x1,y1=b;o={}
    t=D.to_table(filter=(F('bbox','xmin')<x1)&(F('bbox','xmax')>x0)&(F('bbox','ymin')<y1)&(F('bbox','ymax')>y0)&(F('subtype')=='road')&F('class').isin(['motorway','trunk','primary']),columns=['id','geometry'])
    for i,g in zip(t['id'].to_pylist(),t['geometry'].to_pylist()):o[i]=[((x-19.3)*KX,-(y-52)*111.32) for x,y,*_ in wkb.loads(g).coords]
    print(b,len(o),round(time.time()-t0),flush=True);return o
A={}
with CF.ThreadPoolExecutor(3) as e:
    for o in e.map(q,[(x,y,x+3.5,y+2) for x in(14,17.5,21) for y in(48.9,50.9,52.9)]):A.update(o)
pickle.dump(list(A.values()),open('pl.pkl','wb'));print('gotowe',len(A))
