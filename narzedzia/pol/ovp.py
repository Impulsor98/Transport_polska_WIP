import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,math,pickle,sys,time,concurrent.futures as CF
from shapely import wkb
KX=111.32*math.cos(math.radians(52));F=pc.field;N=pickle.load(open('none.pkl','rb'))
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment",filesystem=f,format='parquet')
def job(e):
    n1,n2,p,q=e;d=math.dist(p,q);out={}
    if d>300:return out
    m=min(20,2+d*.12);bs=[(min(p[0],q[0])-m,max(p[0],q[0])+m,min(p[1],q[1])-m,max(p[1],q[1])+m,['motorway','trunk','primary']+(['secondary'] if d<75 else [])+(['tertiary','unclassified'] if d<25 else []))]
    bs+=[(x-1.2,x+1.2,y-1.2,y+1.2,['trunk','primary','secondary','tertiary','residential','unclassified','service']) for x,y in(p,q)]
    for x0,x1,y0,y1,k in bs:
        lo0,lo1,la0,la1=x0/KX+19.3,x1/KX+19.3,52-y1/111.32,52-y0/111.32
        t=D.to_table(filter=(F('bbox','xmin')<lo1)&(F('bbox','xmax')>lo0)&(F('bbox','ymin')<la1)&(F('bbox','ymax')>la0)&(F('subtype')=='road')&F('class').isin(k),columns=['id','geometry'])
        for i,g in zip(t['id'].to_pylist(),t['geometry'].to_pylist()):out[i]=[((x-19.3)*KX,-(y-52)*111.32) for x,y,*_ in wkb.loads(g).coords]
    return out
t0=time.time();W=pickle.load(open('ov.pkl','rb')) if os.path.exists('ov.pkl') else {}
with CF.ThreadPoolExecutor(8) as ex:
    fu={ex.submit(job,e):e[:2] for e in N if e[:2] not in W}
    for u in CF.as_completed(fu):
        try:W[fu[u]]=u.result();print(round(time.time()-t0),fu[u],len(W[fu[u]]),flush=True)
        except Exception as e:print(fu[u],repr(e)[:200],flush=True)
        pickle.dump(W,open('ov.pkl','wb'))
A={}
for o in W.values():A.update(o)
pickle.dump(list(A.values()),open('drogi.pkl','wb'));print('gotowe',len(A))
