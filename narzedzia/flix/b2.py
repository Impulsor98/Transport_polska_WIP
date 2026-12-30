import sys;sys.path.insert(0,'.')
import numpy as np,pickle,json,re,math,zipfile,csv,io,collections as C,statistics as st
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union,nearest_points
from shapely.prepared import prep
from nm import name,foreign
S=pickle.load(open('d.pkl','rb'))[0:2];S,T=S;runs,pl,P,bd=pickle.load(open('r.pkl','rb'))
A='/home/user/mapa-kolejowa/';rd=lambda f:(lambda s:json.loads(re.sub(r',\s*([}\]])',r'\1',s[s.index('{'):s.rindex('}')+1])))(open(A+f).read())
D=rd('data.js');TR=rd('trams.js');BU=rd('buses.js');base=BU['n']+len(BU['st']);PL=unary_union([Polygon([p[:2] for p in b]).buffer(0) for b in D['border']]);pp=prep(PL)
rail={s[0]:i for i,s in enumerate(D['stations']) if s[3]&32}
use=C.Counter(i for r in runs for i in r[1] for _ in r[4]);ST=[];ID={};miss=[];byname={};alias={}
for i,n in sorted((x for x in use.items() if x[0] in pl),key=lambda x:-x[1]):
    nm,ok=name(S[i]['stop_name']);
    if not ok:miss.append((S[i]['stop_name'],nm))
    j=next((k for k in byname.get(nm,[]) if math.dist(ST[k][1:3],P[i])<.6),None)
    if j is None:j=len(ST);ST.append([nm,round(P[i][0],3),round(P[i][1],3),0]);byname.setdefault(nm,[]).append(j)
    ID[i]=base+j
print('dwa razy ta sama nazwa:',[k for k,v in byname.items() if len(v)>1]);print('bez reguły:',miss)
fo={}
for i in use:
    if i in pl:continue
    f=foreign(S[i]['stop_name']);assert f,S[i]['stop_name'];fo.setdefault(f[0],[f[1],[]])[1].append(i)
print('wspólne z koleją:',[k for k in fo if k in rail])
for k,(al,l) in fo.items():
    if k in rail:j=rail[k]
    else:
        i=max(l,key=lambda i:use[i]);x,y=P[i];d=PL.distance(Point(x,y))
        if d>105:
            g=nearest_points(PL,Point(x,y))[0];m=105+max(0,d-160)*.05;x,y=g.x+(x-g.x)/d*m,g.y+(y-g.y)/d*m
        j=base+len(ST);ST.append([k,round(x,3),round(y,3),32]);
        if al:alias[j]=al
    for i in l:ID[i]=j
XY=lambda j:(D['stations'][j][1:3] if j<len(D['stations']) else ST[j-base][1:3])
fgn=lambda j:j<len(D['stations']) or ST[j-base][3]&32
# przebiegi
need=set();R=[]
for rt,ids,ar,dp,b,t in runs:
    q=[];
    for n,i in enumerate(ids):
        j=ID[i]
        if q and q[-1][0]==j:
            if n<=1:q[-1]=[j,ar[n],dp[n],i]   # przed Polską liczy się ostatni przystanek w mieście
            continue
        q.append([j,ar[n],dp[n],i])
    if len(q)<2:continue
    R.append((rt,q,b,t));need.add(T[t]['shape_id'])
SH=C.defaultdict(list)
z=zipfile.ZipFile('eu.zip')
for r in csv.reader(io.TextIOWrapper(z.open('shapes.txt'),'utf-8-sig')):
    if r[0] in need:SH[r[0]].append((int(r[3]),float(r[2]),float(r[1])))
KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
geo={};off=[];want=set();fb={}
for rt,q,b,t in R:
    for x,y in zip(q,q[1:]):want.add((min(x[0],y[0]),max(x[0],y[0])))
    sh=SH[T[t]['shape_id']]
    if not sh:continue
    if isinstance(sh,list) and isinstance(sh[0],tuple) and len(sh[0])==3:
        sh.sort();ll=[(a[1],a[2]) for a in sh];sh=[xy(*a) for a in ll];cu=[0]
        for a,c in zip(ll,ll[1:]):cu.append(cu[-1]+math.hypot((c[0]-a[0])*111.32*math.cos(math.radians((a[1]+c[1])/2)),(c[1]-a[1])*111.32))
        SH[T[t]['shape_id']]=sh=('ok',sh,cu)
    _,p,cu=sh;p_=np.array(p);cost=None;back=[]
    for j,_,_,i in q: # przystanki rosnąco wzdłuż trasy, tak by suma odległości była najmniejsza
        d=np.hypot(p_[:,0]-P[i][0],p_[:,1]-P[i][1])
        if cost is None:cost=d+1e-6*np.arange(len(d));continue
        mn=np.minimum.accumulate(cost);w=np.where(cost<=mn,np.arange(len(d)),0);back.append(np.maximum.accumulate(w));cost=d+mn
    ix=[int(np.argmin(cost))]
    for w in reversed(back):ix.append(int(w[ix[-1]]))
    ix.reverse()
    for n,(j,_,_,i) in zip(ix,q):
        d0=math.hypot(p[n][0]-P[i][0],p[n][1]-P[i][1])
        if d0>1.5:off.append((round(d0,1),S[i]['stop_name']))
    dd=[math.dist(p[n],P[x[3]]) for n,x in zip(ix,q)]
    for (a,_,_,i),(c,_,_,k),u,v,e1,e2 in zip(q,q[1:],ix,ix[1:],dd,dd[1:]):
        want.add((min(a,c),max(a,c)))
        gap=v>u and any(math.dist(p[n],p[n+1])>3 and (i in pl and k in pl or pp.contains(Point(p[n])) or pp.contains(Point(p[n+1]))) for n in range(u,v)) and not(i not in pl and k not in pl)
        if gap:
            if (i in pl)!=(k in pl) and e1<=1.5 and e2<=1.5: # zapamiętaj, gdzie trasa przekracza granicę
                rg=range(u,v) if i in pl else range(v,u,-1);st_=1 if i in pl else -1
                h=next((n for n in rg if pp.contains(Point(p[n])) and not pp.contains(Point(p[n+st_]))),None)
                if h is not None:fb.setdefault((min(a,c),max(a,c)),(p[h],cu[v]-cu[u]))
            continue
        if e1>1.5 or e2>1.5 or cu[v]-cu[u]<math.dist(P[i],P[k])*.95-.5:continue
        key=(min(a,c),max(a,c));g=[(p[n],cu[n]) for n in range(u,v+1)];km=cu[v]-cu[u]
        geo.setdefault(key,C.defaultdict(lambda:[0,None]));e=geo[key][round(km)];e[0]+=len(b);e[1]=(g if a<c else g[::-1],km)
# brakujące odcinki: najkrótsza droga po sieci dróg, którymi jeżdżą inne kursy
import heapq
lost=[k for k in want if k not in geo];N={};PT=[];adj=C.defaultdict(dict)
def nd(x):
    k=(round(x[0]/.06),round(x[1]/.06))
    if k not in N:N[k]=len(PT);PT.append(x)
    return N[k]
for sh in SH.values():
    if not isinstance(sh,tuple):continue
    p=sh[1];l=nd(p[0])
    for x in p[1:]:
        n=nd(x)
        if math.dist(PT[n],PT[l])>3:l=n;continue
        if n!=l:w=.7*math.dist(PT[n],PT[l]);adj[l][n]=adj[n][l]=min(w,adj[l].get(n,9e9));l=n
from scipy.spatial import cKDTree
import os
if os.path.exists('roads.pkl'):
    for w in pickle.load(open('roads.pkl','rb'))+pickle.load(open('pl.pkl','rb')):
        l=nd(w[0])
        for x in w[1:]:
            n=nd(x)
            if n!=l:d=math.dist(PT[n],PT[l]);adj[l][n]=adj[n][l]=min(d,adj[l].get(n,9e9));l=n
kt=cKDTree(PT)
for a,h in enumerate(kt.query_ball_point(PT,.12)):
    for b in h:
        if a<b and b not in adj[a]:w=math.dist(PT[a],PT[b])+.02;adj[a][b]=adj[b][a]=w
none=[]
orig={}
for rt,q,b,t in R:
    for x,y in zip(q,q[1:]):orig[(x[0],y[0])if x[0]<y[0] else(y[0],x[0])]=(P[x[3]],P[y[3]])if x[0]<y[0] else(P[y[3]],P[x[3]])
# za granicę: od polskiego przystanku drogami do najlepszego przejścia, dalej prosto
import shapely
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
PA=np.array(PT);ins=shapely.contains_xy(PL,PA[:,0],PA[:,1]);ii=[];jj=[];ww=[]
for u,q in adj.items():
    for v,w in q.items():ii.append(u);jj.append(v);ww.append(max(w,1e-4))
G_=csr_matrix((ww,(ii,jj)),shape=(len(PT),len(PT)));cr=np.array(sorted({u for u,v in zip(ii,jj) if ins[u] and not ins[v]}));print('przejść',len(cr))
grp=C.defaultdict(list)
for a,c in lost:
    if fgn(a)!=fgn(c):grp[c if fgn(a) else a].append((a,c))
for j,l in grp.items():
    a,c=l[0];d0,s0=kt.query(orig[a,c][0 if a==j else 1]);ds,pr=dijkstra(G_,indices=s0,return_predecessors=True)
    for a,c in l:
        far_=np.array(orig[a,c][1 if a==j else 0]);tot=ds[cr]+.75*np.hypot(*(PA[cr]-far_).T);x=int(cr[np.argmin(tot)])
        if not np.isfinite(ds[x]):continue
        g=[x];kms=0
        while g[-1]!=s0:n=int(pr[g[-1]]);kms+=math.dist(PT[n],PT[g[-1]]);g.append(n)
        g=g[::-1]
        if a!=j:g=g[::-1]
        geo[a,c]={0:[1,([(PT[n],0) for n in g],fb[a,c][1] if (a,c) in fb else kms+1.2*math.dist(PT[x],far_))]}
lost=[k for k in lost if k not in geo]
for a,c in lost:
    A0,C0=orig[a,c];F_=fb.get((a,c));fa=fgn(a)
    if F_:A0,C0=(F_[0],C0) if fa else (A0,F_[0])
    (d1,s0),(d2,t0)=kt.query(A0),kt.query(C0);ds={s0:0};pv={};hp=[(0,s0)];tx_,ty_=PT[t0];done=set()
    while hp:
        _,u=heapq.heappop(hp)
        if u==t0:break
        if u in done:continue
        done.add(u);d=ds[u]
        for v,w in adj[u].items():
            if d+w<ds.get(v,9e9):ds[v]=d+w;pv[v]=u;heapq.heappush(hp,(d+w+.7*math.hypot(PT[v][0]-tx_,PT[v][1]-ty_),v))
    l=math.dist(A0,C0)
    if t0 in ds and d1<3 and d2<3 and ds[t0]<1.7*l+8:
        kms=0;x=t0
        while x!=s0:kms+=math.dist(PT[x],PT[pv[x]]);x=pv[x]
        g=[t0]
        while g[-1]!=s0:g.append(pv[g[-1]])
        geo[a,c]={0:[1,([(PT[n],0) for n in g[::-1]],F_[1] if F_ else kms)]}
    else:none.append((a,c,round(l)));geo[a,c]={0:[1,([],l*1.25)]}
nmj=lambda j:D['stations'][j][0] if j<len(D['stations']) else ST[j-base][0]
pickle.dump([(nmj(a),nmj(c),*orig[a,c]) for a,c,l in none if not(fgn(a) and fgn(c))],open('none.pkl','wb'))
print('z sieci dróg',len(lost)-len(none),'bez przebiegu',[(nmj(a),nmj(c),l) for a,c,l in none])
print('przystanki daleko od trasy',C.Counter(off).most_common(8));tracks={};far={};npt=0
for(a,c),v in geo.items():
    g,km=max(v.values(),key=lambda e:e[0])[1];g=[x[0] for x in g];A0,C0=XY(a),XY(c)
    if fgn(a) and fgn(c):g=[]
    elif fgn(a) or fgn(c): # po drodze aż do granicy, dalej prosto do kropki
        if fgn(a):g=g[::-1]
        n=next((n for n in range(len(g)) if n>3 and not pp.contains(Point(g[n]))and all(not pp.contains(Point(x)) for x in g[n:n+4])),len(g));g=g[:n]
        if fgn(a):g=g[::-1]
    far[f'{a},{c}']=round(km,1)
    if len(g)>1:
        s=list(LineString([A0]+g+[C0]).simplify(.035).coords)[1:-1];o=[];x,y=round(A0[0]*100),round(A0[1]*100)
        for u in s:
            i,j=round(u[0]*100),round(u[1]*100)
            if(i,j)!=(x,y):o+=[i-x,j-y];x,y=i,j
        if o:tracks[f'{a},{c}']=o;npt+=len(o)//2
bad=[]
for(a,c),v in geo.items():
    g,km=max(v.values(),key=lambda e:e[0])[1];l=math.dist(XY(a),XY(c))
    if not fgn(a) and not fgn(c) and (km>2.2*l+8 or km<l*.98-1):bad.append((round(km),round(l),nmj(a),nmj(c)))
def inner(k):
    a,c=k;p=[XY(a)];x,y=round(p[0][0]*100),round(p[0][1]*100);t=tracks.get(f'{a},{c}',[])
    for i in range(0,len(t),2):x+=t[i];y+=t[i+1];p.append((x/100,y/100))
    p.append(XY(c));return max(shapely.LineString([u,v]).intersection(PL).length for u,v in zip(p,p[1:]))
print('proste przez Polskę',sorted(((round(q),nmj(k[0]),nmj(k[1])) for k in geo if (q:=inner(k))>9),reverse=True)[:14])
print('podejrzane',len(bad),sorted(bad,reverse=True)[:12])
print('odcinki',len(geo),'punkty',npt)
# rozkład
v=C.Counter();fast=set()
for rt,q,b,t in R:
    for x,y in zip(q,q[1:]):
        k=(min(x[0],y[0]),max(x[0],y[0]));h=(y[1]-x[2])/60;f=far[f'{k[0]},{k[1]}']
        if f/h>105:fast.add((round(f),y[1]-x[2],nmj(x[0]),nmj(y[0])))
        if h>0:v[min(150,int(far[f'{k[0]},{k[1]}']/h//10*10))]+=1
print('prędkości km/h',sorted(v.items()));print(sorted(fast))
rn={r['route_id']:r['route_short_name'].replace('FlixBus','').strip() for r in csv.DictReader(io.TextIOWrapper(z.open('routes.txt'),'utf-8-sig'))}
ag={r['route_id']:r['agency_id'] for r in csv.DictReader(io.TextIOWrapper(z.open('routes.txt'),'utf-8-sig'))};print(C.Counter(ag[r[0]] for r in R))
G=C.defaultdict(lambda:C.defaultdict(lambda:C.defaultdict(int)));neg=0
for rt,q,b,t in R:
    t0=q[0][2];tm=[]
    for n in range(1,len(q)):
        tm+=[q[n][1]-q[n-1][2]]+([q[n][2]-q[n][1]] if n<len(q)-1 else [])
    if min(tm)<0 or any(x<=0 for x in tm[::2]):neg+=1;continue
    s,dy=t0%1440,t0//1440;m=0
    for d in b:
        if 0<=d+dy<31:m|=1<<(d+dy)
    if m:G[rn[rt],tuple(x[0] for x in q)][tuple(tm)][s]|=m
print('odrzucone przez ujemne czasy',neg);out=[]
for(no,ids),pt in sorted(G.items()):
    n=round(sum(bin(m).count('1') for v in pt.values() for m in v.values())/31)
    out.append([no,n,list(ids),[[list(tm),[x for s,m in sorted(v.items()) for x in(s,m)]] for tm,v in pt.items()]])
dep=C.Counter()
for no,n,ids,pt in out:
    c=sum(bin(v[1][i]).count('1') for v in pt for i in range(1,len(v[1]),2))
    for j in ids:dep[j]+=c
for n,s in enumerate(ST):s.append(round(dep[base+n]/31,1))
# przystanki sezonowe: poza okresem rozkładu, tylko z informacją od kiedy
sea=pickle.load(open('sea.pkl','rb'));P_=pickle.load(open('d.pkl','rb'))[0];ns=len(ST);sn={};bad_=[]
def dest(i):
    n=P_[i]['stop_name']
    if i in pl:return name(n)[0]
    f=foreign(n);return f[0] if f else re.sub(r'\s*\(.*','',n.split(',')[0])
for i,(d,l) in sorted(sea.items(),key=lambda x:x[1][0]):
    nm,ok=name(P_[i]['stop_name'])
    if not ok:bad_.append((P_[i]['stop_name'],nm))
    if any(math.dist(ST[k][1:3],P[i])<.6 for k in byname.get(nm,[])):continue
    if nm in sn:ST[sn[nm]][5][1]+=[[k[0],dest(k[1]),k[2],f,n] for k,f,n in l];continue
    sn[nm]=len(ST);ST.append([nm,round(P[i][0],3),round(P[i][1],3),0,0,[d,[[k[0],dest(k[1]),k[2],f,n] for k,f,n in l]]])
for s in ST[ns:]: # po jednym wpisie na linię, kierunek i godzinę, najczęstsze najpierw
    m={}
    for no,to,h,f,n in s[5][1]:
        e=m.setdefault((no,to),[f,{}]);e[0]=min(e[0],f);e[1][h]=e[1].get(h,0)+n
    s[5][1]=[[no,to,max(e[1],key=e[1].get),e[0]] for (no,to),e in sorted(m.items(),key=lambda x:-sum(x[1][1].values()))[:10]]
print('sezonowe',len(ST)-ns,'bez reguły',bad_);print([s[0] for s in ST[ns:]]);print([s for s in ST if 'Węgorz' in s[0]])
json.dump(ST,open('st.json','w'),ensure_ascii=False)
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
open(A+'flix.js','w').write('// Przystanki FlixBusa. Źródło: FlixMobility Tech GmbH (GTFS), licencja ODbL, pobrano 2026-12-29\nself.FLIX='+J({'n':base,'st':ST,'alias':alias})+';\n')
open(A+'flixrj.js','w').write('// Rozkład i przebieg tras FlixBusa, godziny przeliczone na czas polski. Źródło: FlixMobility Tech GmbH (GTFS), licencja ODbL\nself.FRJ='+J({'tracks':tracks,'km':far,'runs':out})+';\nif(self.onFlix)onFlix();\n')
import os;print({f:os.path.getsize(A+f) for f in('flix.js','flixrj.js')},'stacje razem',base+len(ST),'linie',len({o[0] for o in out}),'warianty',len(out))
print(' ; '.join(s[0]+(f' {s[4]}') for s in ST))
