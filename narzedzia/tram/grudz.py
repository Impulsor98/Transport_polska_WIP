import pyarrow.parquet as pq,struct,math,pickle,collections as C,heapq
KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
t=pq.read_table('../work/sta.parquet',columns=['class','names','bbox','source_tags'],filters=[('class','=','stop_position')]).to_pylist();by=C.defaultdict(list)
for r in t:
    b=r['bbox']
    if 18.65<b['xmin']<18.82 and 53.42<b['ymin']<53.54 and dict(r['source_tags'] or []).get('railway')=='tram_stop' and r['names'] and r['names'].get('primary'): by[r['names']['primary'].replace(' / ','/')].append(xy(b['xmin'],b['ymin']))
gr=C.defaultdict(list);key=lambda p:tuple(round(c,4) for c in p)
for l in pickle.load(open('tracks.pkl','rb')):
    if 18.65<l[0][0]<18.82 and 53.42<l[0][1]<53.54:
        P=[key(xy(*p)) for p in l]
        for a,b in zip(P,P[1:]):
            if a!=b: d=math.dist(a,b);gr[a].append((b,d));gr[b].append((a,d))
nd=list(gr);G=[];own={}
for n,(name,p) in enumerate(sorted(by.items())):
    c=(sum(x for x,_ in p)/len(p),sum(y for _,y in p)/len(p));s=min(nd,key=lambda q:math.dist(q,c));G.append((name,s))
    for q in nd:
        if min(math.dist(q,v) for v in [s,*p])<.045: own.setdefault(q,n)
E={}
for n,(name,s) in enumerate(G):
    D={};h=[(0,s,None)]
    while h:
        d,p,f=heapq.heappop(h)
        if p in D or d>2.5: continue
        D[p]=f;o=own.get(p)
        if o is not None and o!=n:
            k=(min(n,o),max(n,o));L=[]
            q=p
            while q:L.append(q);q=D[q]
            L=[G[o][1]]+L if L[0]!=G[o][1] else L;ln=sum(math.dist(a,b) for a,b in zip(L,L[1:]))
            if k not in E or ln<E[k][0]: E[k]=(ln,L[::-1] if n<o else L)
            continue
        for q,w in gr[p]: heapq.heappush(h,(d+w,q,p))
print(len(G),[(G[a][0],G[b][0],round(v[0],2)) for (a,b),v in E.items()])
pickle.dump(dict(G=G,E={k:v[1] for k,v in E.items()},runs={},cnt={i:0 for i in range(len(G))},sub=0),open('out/grudziadz.pkl','wb'))
