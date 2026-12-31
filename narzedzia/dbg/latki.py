# dokładne drogi dla odcinków, których nie dało się naprawić: python3 latki.py lista.pkl wynik.pkl ; lista: [(klucz,p,q,'road'|'tram')]
import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,math,pickle,sys,time,heapq,collections as C,concurrent.futures as CF
from shapely import wkb
KX=68.54;F=pc.field;L=pickle.load(open(sys.argv[1],'rb'));OUT=sys.argv[2]
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment",filesystem=f,format='parquet')
WG={'motorway':.8,'trunk':.85,'primary':.9,'secondary':.95,'tertiary':1,'unclassified':1.1,'residential':1.15,'living_street':1.4,'service':1.7,'track':2.5,'tram':1,'light_rail':1.1}
def job(e):
    k,p,q,t=e;m=.8+math.dist(p,q)*.35;x0,x1,y0,y1=min(p[0],q[0])-m,max(p[0],q[0])+m,min(p[1],q[1])-m,max(p[1],q[1])+m
    lo0,lo1,la0,la1=x0/KX+19.3,x1/KX+19.3,52-y1/111.32,52-y0/111.32
    T=D.to_table(filter=(F('bbox','xmin')<lo1)&(F('bbox','xmax')>lo0)&(F('bbox','ymin')<la1)&(F('bbox','ymax')>la0)&(F('subtype')==('rail' if t=='tram' else 'road'))&F('class').isin(list(WG)),columns=['class','geometry'])
    W=[(c,[(round((x-19.3)*KX,4),round((52-y)*111.32,4)) for x,y,*_ in wkb.loads(g).coords]) for c,g in zip(T['class'].to_pylist(),T['geometry'].to_pylist())]
    G=C.defaultdict(list);S=[]
    for c,l in W:
        for a,b in zip(l,l[1:]):
            d=math.dist(a,b)
            if d:G[a].append((b,d*WG[c],d));G[b].append((a,d*WG[c],d));S.append((a,b,WG[c]))
    def snap(p):
        o=[]
        for a,b,w in S:
            dx,dy=b[0]-a[0],b[1]-a[1];u=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)));c=(a[0]+u*dx,a[1]+u*dy);d=math.dist(p,c)
            if d<.35:o.append((d*(1 if w<1.3 else 1.5),c,a,b,w))
        return sorted(o)[:6]
    A,Z=snap(p),snap(q)
    if not A or not Z:return k,None,len(W)
    s,t_='s','t'
    for d,c,a,b,w in A:
        for n in(a,b):G[s].append((('A',c,n),0,0));G['A',c,n].append((n,d*4+math.dist(c,n)*w,0))
    for d,c,a,b,w in Z:
        for n in(a,b):G[n].append((('Z',c,n),d*4+math.dist(c,n)*w,0));G['Z',c,n].append((t_,0,0))
    best=None
    for d1,c1,a1,b1,w in A:
        for d2,c2,a2,b2,_ in Z:
            if(a1,b1)==(a2,b2):
                x=(d1+d2)*4+math.dist(c1,c2)*w
                if not best or x<best[0]:best=(x,[c1,c2])
    h=[(0,0,s,None)];pr={};n=0
    while h:
        x,_,v,u=heapq.heappop(h)
        if v in pr:continue
        pr[v]=u
        if v==t_:break
        for b,w,_d in G[v]:
            if b not in pr:n+=1;heapq.heappush(h,(x+w,n,b,v))
    if t_ in pr and(not best or x<best[0]):
        o=[];v=pr[t_]
        while v!=s:o.append(v[1] if v[0] in('A','Z') and isinstance(v[0],str) else v);v=pr[v]
        best=(x,o[::-1])
    return k,best and best[1],len(W)
R=pickle.load(open(OUT,'rb')) if os.path.exists(OUT) else {};t0=time.time()
with CF.ThreadPoolExecutor(10) as ex:
    fu={ex.submit(job,e):e for e in L if e[0] not in R}
    for u in CF.as_completed(fu):
        e=fu[u]
        try:k,P,n=u.result();R[k]=P;print(round(time.time()-t0),k,'prosta %.2f'%math.dist(e[1],e[2]),'droga',P and round(sum(map(math.dist,P,P[1:])),2),n,flush=True)
        except Exception as x:print('BŁĄD',e[0],repr(x)[:150],flush=True)
        pickle.dump(R,open(OUT,'wb'))
