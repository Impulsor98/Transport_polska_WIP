# autobusy: końcówki odcinków prowadzone ulicami, potem równoległe jezdnie zlewane w jedną linię
import math,pickle,collections as C,heapq,time
t0=time.time();R=pickle.load(open('raw.pkl','rb'));d=pickle.load(open('old/bus.przed_ul.pkl','rb'));E=d['E'];G=d['G'];CZ=.05
def segd(q,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/l)) if l else 0;c=(a[0]+dx*t,a[1]+dy*t);return math.dist(q,c),c
class Grid:
    def __init__(s):s.g=C.defaultdict(list)
    def add(s,a,b):
        if a==b:return
        n=max(1,int(math.dist(a,b)/CZ*2));it=(a,b,math.atan2(b[1]-a[1],b[0]-a[0]))
        for c in {(int((a[0]+(b[0]-a[0])*i/n)//CZ),int((a[1]+(b[1]-a[1])*i/n)//CZ)) for i in range(n+1)}:s.g[c].append(it)
    def near(s,q,r=1):
        x,y=int(q[0]//CZ),int(q[1]//CZ)
        for i in range(-r,r+1):
            for j in range(-r,r+1):yield from s.g.get((x+i,y+j),())
raw=Grid()
for a,b in R:raw.add(a,b)
off=lambda q:min((segd(q,a,b)[0] for a,b,_ in raw.near(q)),default=.05)
def dense(P,st=.01):
    o=[P[0]]
    for a,b in zip(P,P[1:]):
        n=max(1,math.ceil(math.dist(a,b)/st))
        o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
    return o
def dp(P,tol):
    if len(P)<3:return P
    m=max((segd(P[i],P[0],P[-1])[0],i) for i in range(1,len(P)-1));return [P[0],P[-1]] if m[0]<tol else dp(P[:m[1]+1],tol)[:-1]+dp(P[m[1]:],tol)
ln=lambda P:sum(math.dist(a,b) for a,b in zip(P,P[1:]))
loc={}
def local(c): # siatka ulic w promieniu ok. 0,45 km od przystanku
    if c in loc:return loc[c]
    nd=C.defaultdict(list);cell=C.defaultdict(list);seen=set()
    for a,b,_ in raw.near(c,9):
        if (a,b) in seen:continue
        seen.add((a,b));Q=[(round(x,3),round(y,3)) for x,y in dense([a,b],.015)]
        for p,q in zip(Q,Q[1:]):
            if p!=q:w=math.dist(p,q);nd[p].append((q,w));nd[q].append((p,w))
    for p in nd:cell[int(p[0]//.012),int(p[1]//.012)].append(p)
    loc[c]=(nd,cell);return loc[c]
def around(cell,p,r):
    k=math.ceil(r/.012);x,y=int(p[0]//.012),int(p[1]//.012)
    return [(q,math.dist(p,q)) for i in range(-k,k+1) for j in range(-k,k+1) for q in cell.get((x+i,y+j),()) if math.dist(p,q)<=r]
def sharp(P):
    o=0
    for a,b,c in zip(P,P[1:],P[2:]):
        if abs(math.remainder(math.atan2(c[1]-b[1],c[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi))>2.05:o+=1
    return o
def calm(P): # wycina krótkie ząbki
    ch=True
    while ch:
        ch=False
        for i in range(1,len(P)-1):
            a,b,c=P[i-1:i+2]
            if min(math.dist(a,b),math.dist(b,c))<.03 and sharp([a,b,c]):P=P[:i]+P[i+1:];ch=True;break
    return P
def route(s,T): # T: odcinek dalej; dołączamy do niego tam, gdzie cała droga wychodzi najkrótsza
    nd,cell=local(s);A=around(cell,s,.03) or around(cell,s,.06) or around(cell,s,.14);D0=dense(T,.01);rem=ln(D0);tot=rem;B={};acc=0
    for i,p in enumerate(D0[:-1]):
        if i:acc+=math.dist(D0[i-1],p)
        if acc>.35:break
        for q,w in around(cell,p,.012):
            c=rem-acc+w
            if q not in B or c<B[q][0]:B[q]=(c,i)
    if not A or not B:return None
    D={};h=[(w*2,p,None) for p,w in A];heapq.heapify(h);best=(1e9,None);lim=.8
    while h:
        w,p,f=heapq.heappop(h)
        if p in D:continue
        if w>lim or w>=best[0]:break
        D[p]=f
        if p in B and w+B[p][0]<best[0]:best=(w+B[p][0],p)
        for q,x in nd[p]:
            if q not in D:heapq.heappush(h,(w+x,q,p))
        for q,x in around(cell,p,.012):
            if q not in D:heapq.heappush(h,(w+x*2+.004,q,p))
    if not best[1]:return None
    p=best[1];k=B[p][1];o=[]
    while p:o.append(p);p=D[p]
    return o[::-1],D0[k:]
fake=ok=0;left=[]
def head(L,k):
    global fake,ok
    n=max(1,int(math.dist(L[0],L[1])/.01));m=max(off((L[0][0]+(L[1][0]-L[0][0])*i/n,L[0][1]+(L[1][1]-L[0][1])*i/n)) for i in range(n+1))
    if m<=.018:return L
    fake+=1
    if len(L)>2:
        r=route(L[0],L[1:])
        if r:
            M=calm(dp([L[0]]+dp(r[0],.004)+r[1],.0025))
            if sharp(M)<=sharp(L) and ln(M)<=ln(L)+.18:ok+=1;return M
    left.append((round(m,3),k));return L
for k in E:E[k]=head(E[k],k);E[k]=head(E[k][::-1],k)[::-1]
print('zmyślone',fake,'poprowadzone ulicą',ok,'zostało',len(left),[(m,G[a][0],G[b][0]) for m,(a,b) in sorted(left)[::-1][:12]],round(time.time()-t0))
# zlewanie: najpierw tory tramwajowe, potem odcinki od najczęściej używanych
use=C.Counter()
for (no,q,tm),c in d['runs'].items():
    for u,v in zip(q,q[1:]):use[min(u,v),max(u,v)]+=len(c)
can=Grid()
for L in pickle.load(open('out/warszawa.pkl','rb'))['E'].values():
    for a,b in zip(L,L[1:]):can.add(a,b)
RAD=.021;moved=bak=0
for k in sorted(E,key=lambda k:-use[k]):
    P=dense(E[k],.01);n=len(P);T=[None]*n
    for i in range(1,n-1):
        a=P[max(0,i-1)];b=P[min(n-1,i+1)];an=math.atan2(b[1]-a[1],b[0]-a[0]);best=(.034 if T[i-1] else RAD,None)
        for u,v,w in can.near(P[i]):
            if abs(math.sin(an-w))>.42:continue
            x,c=segd(P[i],u,v)
            if x<best[0]:best=(x,c)
        if best[1]:T[i]=(best[1][0]-P[i][0],best[1][1]-P[i][1])
    i=0 # krótkie przyklejenia pomijamy
    while i<n:
        if T[i] is None:i+=1;continue
        j=i
        while j<n and T[j] is not None:j+=1
        if j-i<(8 if i>3 and j<n-4 else 3) and n>8:T[i:j]=[None]*(j-i)
        i=j
    on=[i for i in range(n) if T[i]];S=[(0,0)]*n
    if on:
        import bisect
        for i in range(n):
            if T[i]:S[i]=T[i];continue
            z=bisect.bisect(on,i);l=on[z-1] if z else None;r=on[z] if z<len(on) else None
            wl=max(0,1-(i-l)/4) if l is not None else 0;wr=max(0,1-(r-i)/4) if r is not None else 0
            if l is not None and r is not None and r-l<=8:f=(i-l)/(r-l);S[i]=(T[l][0]*(1-f)+T[r][0]*f,T[l][1]*(1-f)+T[r][1]*f)
            else:S[i]=tuple((T[l][q]*wl if wl else 0)+(T[r][q]*wr if wr else 0) for q in(0,1))
        moved+=len(on)
    Q=[P[0]]+[(p[0]+s[0],p[1]+s[1]) for p,s in zip(P[1:-1],S[1:-1])]+[P[-1]];Q=calm(dp(Q,.002));bak+=sharp(Q)>sharp(E[k]);Q=E[k] if sharp(Q)>sharp(E[k]) else Q;E[k]=Q
    for a,b in zip(Q,Q[1:]):can.add(a,b)
print('cofnięte',bak,'przyklejone punkty',moved,'km',round(sum(map(ln,E.values()))),round(time.time()-t0))
# ostrogi: kropka tuż obok ulicy, do której linie zjeżdżają trójkątem → kropka na ulicę
inc=C.defaultdict(list)
for k in E:inc[k[0]].append((k,0));inc[k[1]].append((k,1))
def cut(D,c,lim=.12): # najbliższe c miejsce na początku odcinka
    acc=0;b=(9,0,9)
    for i,p in enumerate(D):
        if i:acc+=math.dist(D[i-1],p)
        if acc>lim:break
        x=math.dist(p,c)
        if x<=.032 and x*1.15-acc<b[2]-1e-6:b=(x,i,x*1.15-acc)
    return b
def spread(c,Ds,r=.025):
    an=[]
    for D in Ds:
        p=next((p for p in D if math.dist(p,c)>r),D[-1]);an.append(math.atan2(p[1]-c[1],p[0]-c[0]))
    return max((abs(math.remainder(x-y,2*math.pi)) for x in an for y in an),default=0)
moved=[]
for g,l in inc.items():
    if g in d['shared'] or len(l)<2:continue
    Ds=[dense(E[k] if not z else E[k][::-1],.005) for k,z in l];w=[use[k] for k,_ in l];o=G[g][1];tot=sum(w)
    if spread(o,Ds)>2.2:continue
    best=None
    for D in Ds:
        for c in D[1:14]:
            if math.dist(c,o)>.045:break
            q=[cut(X,c) for X in Ds]
            if sum(x*y[0] for x,y in zip(w,q))/tot>.034 or max(y[0] for y in q)>1:continue
            if spread(c,[X[y[1]:] for X,y in zip(Ds,q)])<2.6:continue
            v=math.dist(c,o)+2*sum(x*y[0] for x,y in zip(w,q))/tot
            if best is None or v<best[0]:best=(v,c,q)
    if not best:continue
    c=best[1];ok=True;N=[]
    for (k,z),D,(x,i,_) in zip(l,Ds,best[2]):
        Q=calm(dp([c]+[p for p in D[i:] if math.dist(p,c)>.004],.002));N.append((k,Q[::-1] if z else Q));ok&=len(Q)>1
    if not ok:continue
    for k,Q in N:E[k]=Q
    G[g]=(G[g][0],c);moved.append((round(math.dist(c,o)*1000),G[g][0],g))
print('ostrogi',len(moved),sorted(moved)[::-1][:12],[m for m in moved if 'Centralny' in m[1]])
pickle.dump(d,open('out/bus.pkl','wb'))
