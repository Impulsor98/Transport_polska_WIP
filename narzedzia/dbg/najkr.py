exec(open('hopy.py').read().split("if __name__")[0])
import heapq
act=set()
for s in D['segs']:
    v=[x if x>=0 else -x-1 for x in s[3]]
    if s[1] in('a','r') or True:
        for a,b in zip(v,v[1:]):act.add((min(a,b),max(a,b),s[1]))
print(C.Counter(x[2] for x in act))
AE={(a,b) for a,b,s in act if s=='a'}
GEO={};adjN=C.defaultdict(list)
def dirp(P_,r=.25):
    a=P_[0]
    for p in P_[1:]:
        if d(a,p)>=r:return math.atan2(p[1]-a[1],p[0]-a[0])
    p=P_[-1];return math.atan2(p[1]-a[1],p[0]-a[0])
for (u,v) in AE:
    if (u,v) not in TR:continue
    P_=eg(u,v);L=sum(map(d,P_,P_[1:]));GEO[u,v]=(L,dirp(P_),dirp(P_[::-1]));GEO[v,u]=(L,dirp(P_[::-1]),dirp(P_))
    adjN[u].append(v);adjN[v].append(u)
ang=lambda a,b:abs(math.remainder(a-b,2*math.pi))
def best(a,b,mx):
    h=[(0,a,None)];S={}
    while h:
        x,v,p=heapq.heappop(h)
        if (v,p) in S:continue
        S[v,p]=x
        if v==b:
            return x
        for w in adjN[v]:
            if p is not None and (w==p or ang(GEO[v,w][1],GEO[v,p][1])<.6):continue # zmiana kierunku jazdy
            y=x+GEO[v,w][0]
            if y<=mx and (w,v) not in S:heapq.heappush(h,(y,w,v));PRE.setdefault((w,v),(y,v,p)) if (w,v) not in PRE or PRE[w,v][0]>y else None
            if y<=mx and PRE.get((w,v),(1e9,))[0]>y:PRE[w,v]=(y,v,p)
    return None
# najkrótszy czas na odcinku
tm={}
for p in J['poc']:
    H=J['seq'][p[3]];H=H if isinstance(H[0],int) else H[0]
    for pat in p[4] if isinstance(p[4],list) else []:pass
E=[]
for i,h in enumerate(J['hops']):
    if not use[i] or any(ST[v] is None for v in h):continue
    L=0;ok=True
    for a,b in zip(h,h[1:]):
        if (min(a,b),max(a,b)) not in TR:ok=False;break
        g_=eg(a,b);L+=sum(map(d,g_,g_[1:]))
    if not ok or len(h)<3:continue
    PRE={};x=best(h[0],h[-1],L-max(.8,.04*L))
    if x is not None:
        o=[h[-1]];k=min((k for k in PRE if k[0]==h[-1]),key=lambda k:PRE[k][0]);
        while k and k[1] is not None:
            _,v,p=PRE[k];o.append(v);k=(v,p) if p is not None else None
        E.append((round(L-x,1),i,round(L,1),round(x,1),use[i],[ST[v][0] or '·' for v in h],[ST[v][0] or '·' for v in o[::-1]],o[::-1]))
print(len(E))
import pickle;pickle.dump(E,open('najkr.pkl','wb'))
for e in sorted(E,reverse=True,key=lambda e:e[0]/e[2]):print(e[0],'|',e[2],'→',e[3],'x',e[4],'|',', '.join(e[5])[:170],'||',', '.join(x for x in e[6] if x not in e[5])[:90])
