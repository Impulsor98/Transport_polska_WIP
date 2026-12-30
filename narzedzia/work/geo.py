import json,math,pickle,heapq,collections as C,time
from scipy.spatial import cKDTree
KX=111.32*math.cos(math.radians(52));xy=lambda p:((p[0]-19.3)*KX,(p[1]-52)*111.32)
dist=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
N=json.load(open('net.json'));nodes,segs=N['nodes'],N['segs'];_,S=pickle.load(open('seg.pkl','rb'))
cnt=C.Counter();R=[]
for s in S:
    g=[(round(p[0],6),round(p[1],6)) for p in s['g']];R.append(g)
    for p in set(g): cnt[p]+=1
    cnt[g[0]]+=1;cnt[g[-1]]+=1
vid={};V=[];adj=[]
def vert(p):
    if p not in vid: vid[p]=len(V);V.append(xy(p));adj.append([])
    return vid[p]
G=[]
for s,g in zip(S,R):
    f=s['f'];kind=3 if 'is_under_construction' in f else 2 if 'is_abandoned' in f else 1 if 'is_disused' in f else 0
    nar=s['c']=='narrow_gauge';i0=0;run=0
    for i in range(1,len(g)):
        run+=dist(xy(g[i-1]),xy(g[i]))
        if cnt[g[i]]>1 or i==len(g)-1 or run>.5:     # gęste wierzchołki ułatwiają dowiązanie stacji
            a,b=vert(g[i0]),vert(g[i]);geo=[xy(p) for p in g[i0:i+1]];l=sum(dist(p,q) for p,q in zip(geo,geo[1:]))
            G.append(geo);k=len(G)-1;adj[a].append((b,l,kind,nar,k,1));adj[b].append((a,l,kind,nar,k,0));i0=i;run=0
import os
if os.path.exists('ov/con.json'):
    for e in json.load(open('ov/con.json'))['elements']:
        if e['tags'].get('construction') in('subway','tram') or e['tags'].get('service'): continue
        g=[(round(p['lon'],6),round(p['lat'],6)) for p in e['geometry']]
        for i in range(len(g)-1):
            if g[i]==g[i+1]: continue
            a,b=vert(g[i]),vert(g[i+1]);l=dist(V[a],V[b]);G.append([V[a],V[b]]);k=len(G)-1;adj[a].append((b,l,3,False,k,1));adj[b].append((a,l,3,False,k,0))
if os.path.exists('day/ways.jsonl'):    # tory z archiwum OSM (2024) tam, gdzie brak ich w Overture
    import re;T0=cKDTree(V);nd=0
    for q in map(json.loads,open('day/ways.jsonl')):
        t=q['tags'];r=t.get('railway') or ('abandoned' if 'abandoned:railway' in t else 'disused' if 'disused:railway' in t else 'construction' if 'construction:railway' in t else '')
        if r not in('rail','narrow_gauge','light_rail','construction','disused','abandoned') or t.get('service') or not q['wkt'].startswith('LINESTRING'): continue
        g=[tuple(map(float,z.split())) for z in re.findall(r'-?[\d.]+ -?[\d.]+',q['wkt'])]
        g=[(round(a,6),round(b,6)) for a,b in g]
        if all(T0.query(xy(z))[0]<.03 for z in g): continue
        kd=2 if r=='abandoned' else 1 if r=='disused' else 3 if r=='construction' else 0;nd+=1
        for u,v in zip(g,g[1:]):
            if u==v: continue
            pu,pv=xy(u),xy(v);m_=max(1,int(dist(pu,pv)/.4));ids=[vert(u)]
            for e in range(1,m_): ids.append(vert((round(u[0]+(v[0]-u[0])*e/m_,6),round(u[1]+(v[1]-u[1])*e/m_,6))))
            ids.append(vert(v))
            for a,b in zip(ids,ids[1:]):
                l=dist(V[a],V[b]);G.append([V[a],V[b]]);k=len(G)-1;adj[a].append((b,l,kd,r=='narrow_gauge',k,1));adj[b].append((a,l,kd,r=='narrow_gauge',k,0))
    print('tory z archiwum',nd)
T=cKDTree(V)
ends=[v for v in range(len(V)) if len(adj[v])<=1];TE=cKDTree([V[v] for v in ends]);seam=0
def link(a,b,w):
    global seam
    G.append([V[a],V[b]]);k=len(G)-1;adj[a].append((b,w,0,False,k,1));adj[b].append((a,w,0,False,k,0));seam+=1
for v in ends:
    for o in T.query_ball_point(V[v],.12):
        if o!=v: link(v,o,dist(V[v],V[o])*3+.03)
    for j in TE.query(V[v],k=4,distance_upper_bound=.6)[1]:
        if j>=len(ends): continue
        o=ends[j];d=dist(V[v],V[o])
        if o>v and d>.12: link(v,o,d*5+.2)
print('zszyte',seam,'graf',len(V),len(G))
MUL={'a':(1,3,7,2.5),'r':(1,1.2,2,1),'u':(1,.9,1.3,1.3),'b':(1.2,1.1,1.1,.6)}
def route_(pa,pb,st,narrow,rad=.45):
    d0=dist(pa,pb);A=T.query_ball_point(pa,min(rad,d0*.45));B=set(T.query_ball_point(pb,min(rad,d0*.45)))
    if not A or not B: return None
    best={};H=[];pr={}
    m=MUL[st];hm=.6 if st=='b' else .9 if st=='u' else 1
    for v in A:
        c=dist(V[v],pa)*2.5;best[v]=c;heapq.heappush(H,(c+dist(V[v],pb)*hm,c,v));pr[v]=None
    lim=d0*2.6*max(m)+4;done=set();goal=None;gc=1e9
    while H:
        f,c,v=heapq.heappop(H)
        if f>min(lim,gc): break
        if v in done: continue
        done.add(v)
        if v in B and c+dist(V[v],pb)*2.5<gc: goal=v;gc=c+dist(V[v],pb)*2.5
        for o,l,kind,nar,k,fw in adj[v]:
            w=c+l*m[kind]*(1 if nar==narrow else 2.2)
            if w<best.get(o,1e9): best[o]=w;pr[o]=(v,k,fw);heapq.heappush(H,(w+dist(V[o],pb)*hm,w,o))
    if goal is None: return None
    out=[];v=goal
    while pr[v]:
        u,k,fw=pr[v];g=G[k] if fw else G[k][::-1];out.append(g);v=u
    pts=[]
    for g in reversed(out): pts+=g if not pts else g[1:]
    return pts or None
leng=lambda p:sum(dist(a,b) for a,b in zip(p,p[1:]))
def proj(p,pa,pb,la,ra=.3):
    # utnij wierzchołki tuż przy stacji i dowiąż do kropki
    d=dist(pa,pb);r=min(ra,d*.2);i=0;j=len(p)
    while i<j-1 and dist(p[i],pa)<r: i+=1
    while j>i+1 and dist(p[j-1],pb)<r: j-=1
    return [pa]+[q for q in p[i:j]]+[pb]
t0=time.time()
# kropka na torze
for x in nodes:
    x['p']=tuple(x['p'])
    if not x['h']:
        d,j=T.query(x['p'])
        if d<.4: x['p']=V[j]
# punkty o przybliżonym położeniu: przesuń na tor według kilometrażu
moved=set()
for n,st,_,ids in segs:
    i=0
    while i<len(ids):
        if not nodes[ids[i]]['h'] or ids[i] in moved: i+=1;continue
        j=i
        while j<len(ids) and nodes[ids[j]]['h'] and ids[j] not in moved: j+=1
        if 0<i and j<len(ids):
            a,b=nodes[ids[i-1]]['p'],nodes[ids[j]]['p'];p=route_(a,b,st,0)
            if p:
                L=leng(p);D=dist(a,b)
                for q in ids[i:j]:
                    t=min(1,dist(a,nodes[q]['p'])/D)*L;run=0
                    for u,v in zip(p,p[1:]):
                        s=dist(u,v)
                        if run+s>=t: e=(t-run)/max(s,1e-9);nodes[q]['p']=(u[0]+(v[0]-u[0])*e,u[1]+(v[1]-u[1])*e);break
                        run+=s
                    moved.add(q)
        i=j
print('przesunięte na tor',len(moved))
exec(open('layout.py').read().split('P0=[')[0].split('N=json')[0])
P0=[x['p'] for x in nodes]
src=open('layout.py').read();blk=src[src.index('def edges():'):src.index('seq=[[')]
blk=blk.replace("if d>30:","if False:")
exec(blk)
used=sorted({(v if v>=0 else -v-1) for s in segs for v in s[4]})
E={};bad=[]
rk={'a':0,'r':1,'b':2,'u':3}
for s in sorted(segs,key=lambda s:rk[s[1]]):
    seq=[v if v>=0 else -v-1 for v in s[4]];nar=s[0][0]=='W' and s[0]!='WKD'
    for a,b in zip(seq,seq[1:]):
        k=(min(a,b),max(a,b))
        if k in E: continue
        pa,pb=P0[k[0]],P0[k[1]];d=dist(pa,pb)
        p=route_(pa,pb,s[1],nar) or route_(pa,pb,s[1],nar,1.6)
        if p:
            l=leng(p)
            if l>d*2+1.5: bad.append((s[0],s[1],nodes[k[0]]['n'],nodes[k[1]]['n'],round(d,1),round(l,1)));p=None if l>d*2.6+3 else p
        else: bad.append((s[0],s[1],nodes[k[0]]['n'],nodes[k[1]]['n'],round(d,1),None))
        E[k]=proj(p,pa,pb,0) if p else [pa,pb]
# PSARY: zjazd z CMK (4) na linię 64, łącznica 570. Oba tory dzielimy we wspólnym punkcie skrzyżowania.
def split(l1,a1,b1,l2,a2,b2):
    ii=lambda n:[i for i,x in enumerate(nodes) if x['n']==n][0]
    K=[(min(p),max(p)) for p in((ii(a1),ii(b1)),(ii(a2),ii(b2)))]
    dens=lambda p:[(p[i][0]+(p[i+1][0]-p[i][0])*t/20,p[i][1]+(p[i+1][1]-p[i][1])*t/20,i) for i in range(len(p)-1) for t in range(20)]
    A,B=dens(E[K[0]]),dens(E[K[1]]);TT=cKDTree([q[:2] for q in B]);d,j=TT.query([q[:2] for q in A]);m=int(d.argmin());ia,ib=A[m][2],B[int(j[m])][2];c=A[m][:2]
    nodes.append(dict(n='Psary',p=c,a=0,f=0,h=0));P0.append(c);v=len(nodes)-1;used.append(v)
    for (u,w),i in((K[0],ia),(K[1],ib)):
        g=E.pop((u,w));E[(u,v)]=list(g[:i+1])+[c];E[(w,v)]=(([c]+list(g[i+1:]))[::-1])
        for s in segs:
            q=s[4];n_=[x if x>=0 else -x-1 for x in q]
            for t in range(len(q)-1,0,-1):
                if {n_[t-1],n_[t]}=={u,w}: q.insert(t,-v-1)
    print('skrzyżowanie',l1,l2,'odległość torów km',round(float(d.min()),3))
split('4','Włoszczowa Północ','Zawiercie','64','Wola Kuczkowska','Kozłów')
inv=lambda p:(p[0]/KX+19.3,p[1]/111.32+52)
if not os.path.exists('day/ways.jsonl'): json.dump([[inv(P0[a]),inv(P0[b])] for (a,b),q in E.items() if len(q)==2 and dist(P0[a],P0[b])>.8 and T.query(((P0[a][0]+P0[b][0])/2,(P0[a][1]+P0[b][1])/2))[0]>.15],open('miss.json','w'))
print('krawędzie',len(E),'problemy',len(bad),round(time.time()-t0),'s')
for b in bad: print(*b,end=' ; ')
pickle.dump(dict(used=used,nodes=nodes,segs=segs,names=N['names'],E=E),open('lay.pkl','wb'))
