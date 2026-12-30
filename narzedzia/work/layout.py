import json,math,collections as C,heapq,pickle,re
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
N=json.load(open('net.json'));nodes=N['nodes'];segs=N['segs'];P0=[tuple(x['p']) for x in nodes]
dist=lambda a,b:math.hypot(a[0]-b[0],a[1]-b[1])
# 1. scal odcinki bez zatrzymań z równoległymi liniami (węzły pośrednie)
def edges():
    A=C.defaultdict(dict)
    for s in segs:
        for a,b in zip(s[3],s[3][1:]):
            d=dist(P0[a],P0[b]);A[a][b]=d;A[b][a]=d
    return A
for s in segs:
    q=[s[3][0]]
    for a,b in zip(s[3],s[3][1:]):
        d=dist(P0[a],P0[b])
        if d>30:
            m=int(d//15)
            for t in range(1,m):
                nodes.append(dict(n='',p=tuple(P0[a][k]+(P0[b][k]-P0[a][k])*t/m for k in(0,1)),a=0,f=0,h=1));P0.append(nodes[-1]['p']);q.append(-len(nodes))
        q.append(b)
    s.append(q)
A=edges();ins=0
for s in segs:
    ids=s[3];out=[ids[0]]
    for a,b in zip(ids,ids[1:]):
        d0=dist(P0[a],P0[b]);best=None
        H=[(0,a,None)];pr={}
        while H:
            d,u,p=heapq.heappop(H)
            if u in pr: continue
            pr[u]=p
            if u==b: break
            for v,w in A[u].items():
                if v in pr or (u==a and v==b): continue
                # odległość od prostej a-b
                ux,uy=P0[b][0]-P0[a][0],P0[b][1]-P0[a][1];t=((P0[v][0]-P0[a][0])*ux+(P0[v][1]-P0[a][1])*uy)/max(.01,d0*d0)
                off=abs((P0[v][0]-P0[a][0])*uy-(P0[v][1]-P0[a][1])*ux)/max(.1,d0)
                if off>max(.8,.12*d0) or t<-.05 or t>1.05 or d+w>d0*1.12+.4: continue
                heapq.heappush(H,(d+w,v,u))
        if b in pr:
            path=[];u=pr[b]
            while u is not None and u!=a: path.append(u);u=pr[u]
            if len(path)<=40: 
                for v in reversed(path):
                    if v not in ids and v not in out: out.append(-v-1);ins+=1
        out.append(b)
    if any(v<0 for v in s[4]): out=s[4]
    s[4]=out     # ujemne = przejazd bez postoju
print('wstawione',ins)
seq=[[(-v-1 if v<0 else v) for v in s[4]] for s in segs]
used=sorted({v for q in seq for v in q});print('węzły',len(used))
# 2. kierunki oktylinearne: beam search wzdłuż linii
DIR=[(math.cos(k*math.pi/4),math.sin(k*math.pi/4)) for k in range(8)]
byline=C.OrderedDict()
for i,s in enumerate(segs): byline.setdefault(s[0],[]).append(i)
chains=[]
for n,ix in byline.items():
    cur=None
    for i in ix:
        if cur and cur[-1]==seq[i][0]: cur+=seq[i][1:]
        else:
            cur=list(seq[i]);chains.append(cur)
L=lambda c:sum(dist(P0[a],P0[b]) for a,b in zip(c,c[1:]))
chains.sort(key=lambda c:-L(c))
fixed={}
for c in chains:
    e=[dist(P0[a],P0[b]) for a,b in zip(c,c[1:])]
    beam=[(0,-1,P0[c[0]],None)];
    for i,(a,b) in enumerate(zip(c,c[1:])):
        lo=max(0,i-4);loc=sum(e[lo:i+5])/len(e[lo:i+5]);tol=min(4.2,max(.45,.55*loc))
        T=P0[b];new={}
        for st in beam:
            for k in range(8):
                if (a,b) in fixed and fixed[a,b]!=k: continue
                turn=0 if st[1]<0 else min((k-st[1])%8,(st[1]-k)%8)
                if turn>2 and (a,b) not in fixed: continue
                d=DIR[k];q=st[2];s_=max(e[i]*.35,min(e[i]*1.5,(T[0]-q[0])*d[0]+(T[1]-q[1])*d[1]))
                r=(q[0]+d[0]*s_,q[1]+d[1]*s_)
                cost=st[0]+(dist(r,T)/tol)**2+[0,1.6,4,9,16][turn]
                key=(k,round(r[0]/tol*3),round(r[1]/tol*3))
                if key not in new or new[key][0]>cost: new[key]=(cost,k,r,st)
        beam=heapq.nsmallest(120,new.values(),key=lambda z:z[0])
    s=min(beam,key=lambda z:z[0]);ks=[]
    while s[3]: ks.append(s[1]);s=s[3]
    for (a,b),k in zip(zip(c,c[1:]),reversed(ks)):
        if (a,b) not in fixed: fixed[a,b]=k;fixed[b,a]=(k+4)%8
# 3. globalne najmniejsze kwadraty + minimalna długość
ix={v:i for i,v in enumerate(used)};n=len(used)
E=[(a,b) for a,b in fixed if a<b];deg=C.Counter(v for e in E for v in e)
X=np.array([P0[v] for v in used]);X0=X.copy()
big={'Warszawa Centralna','Kraków Główny','Gdańsk Główny','Poznań Główny','Szczecin Główny','Wrocław Główny','Lublin Główny','Białystok','Łódź Kaliska','Rzeszów Główny','Katowice','Olsztyn Główny'}
for it in range(6):
    R=[];Cc=[];V=[];B=[];r=0
    def row(co,b,w):
        global r
        for c,v in co: R.append(r);Cc.append(c);V.append(v*w)
        B.append(b*w);r+=1
    for a,b in E:
        d=DIR[fixed[a,b]];i,j=ix[a],ix[b];l0=dist(P0[a],P0[b]);nx,ny=-d[1],d[0]
        w=14/max(.6,min(l0,6))**.5
        row([(2*j,nx),(2*j+1,ny),(2*i,-nx),(2*i+1,-ny)],0,w)
        l=float((X[j]-X[i])@np.array(d));tgt=max(.75,l0*.55,min(l,l0*1.5))
        row([(2*j,d[0]),(2*j+1,d[1]),(2*i,-d[0]),(2*i+1,-d[1])],tgt,.55 if l>=tgt-.05 else 3)
    for v in used:
        i=ix[v];w=.5 if deg[v]<=2 else .6
        if nodes[v]['n'] in big: w=2
        if deg[v]==1 or nodes[v].get('b'): w=.9
        row([(2*i,1)],X0[i,0],w);row([(2*i+1,1)],X0[i,1],w)
    M=sp.csr_matrix((V,(R,Cc)),shape=(r,2*n));sol=sl.spsolve((M.T@M).tocsc(),M.T@np.array(B));X=sol.reshape(-1,2)
dv=np.hypot(*(X-X0).T);an=[]
for a,b in E:
    v=X[ix[b]]-X[ix[a]];g=math.degrees(math.atan2(v[1],v[0]))%45;an.append(min(g,45-g))
print('przesunięcie km śr/95%/max',dv.mean().round(2),np.percentile(dv,95).round(2),dv.max().round(1),'odchył kąta śr/95%',np.mean(an).round(2),np.percentile(an,95).round(1))
pickle.dump(dict(used=used,X=X,nodes=nodes,segs=segs,names=N['names'],byline=dict(byline)),open('lay.pkl','wb'))
