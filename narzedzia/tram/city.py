# jedno miasto: python3 city.py klucz  → out/klucz.pkl
import sys,zipfile,csv,io,re,math,pickle,heapq,collections as C
from datetime import date,timedelta
from cfg import CITY
key=sys.argv[1];cf=CITY[key];KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
z=zipfile.ZipFile(f'z/{cf["feed"]}.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig')) if f in z.namelist() else iter(())
routes={r['route_id']:r['route_short_name'].strip() for r in rd('routes.txt') if r['route_type'] in(('3',) if key=='bus' else ('0','900'))}
if key=='gzm': routes={k:v.lstrip('T') for k,v in routes.items()}
trips={t['trip_id']:t for t in rd('trips.txt') if t['route_id'] in routes}
# dni
F0=date(2026,12,29);N=31;ds=lambda d:d.strftime('%Y%m%d');days=C.defaultdict(set)
for r in rd('calendar.txt'):
    a,b=[date(int(r[k][:4]),int(r[k][4:6]),int(r[k][6:])) for k in('start_date','end_date')];w=[r[k]=='1' for k in 'monday tuesday wednesday thursday friday saturday sunday'.split()]
    while a<=b:
        if w[a.weekday()]: days[r['service_id']].add(ds(a))
        a+=timedelta(1)
for r in rd('calendar_dates.txt'): (days[r['service_id']].add if r['exception_type']=='1' else days[r['service_id']].discard)(r['date'])
use=C.Counter(d for t in trips.values() for d in days[t['service_id']])
full=C.defaultdict(list)
for d,n in use.items():full[date(int(d[:4]),int(d[4:6]),int(d[6:])).weekday()].append((n,d))
HOL={'20270101','20270106','20261224','20261225','20261226','20261111','20261101','20261231','20260604','20250619','20251111','20251224','20251225','20251226'};sub=0;src=[]
def pick(d):
    global sub
    s=ds(d)
    if s in use and use[s]>.25*max(use.values()): return s
    sub+=1;w=6 if s in HOL else d.weekday();l=[x for x in full.get(w,[]) if x[1] not in HOL];
    if s>='20270104': l=[x for x in l if not '20261224'<=x[1]<='20270103'] or l
    if not l: l=[x for q in((0,1,2,3,4) if w<5 else (w,)) for x in full.get(q,[]) if x[1] not in HOL] or [x for q in full.values() for x in q]
    top=max(l)[0];l=[x for x in l if x[0]>=.8*top];return min(l,key=lambda x:abs((date(int(x[1][:4]),int(x[1][4:6]),int(x[1][6:]))-d).days))[1]
DAY=[pick(F0+timedelta(k)) for k in range(N)]
sub=sum(1<<k for k in range(N) if DAY[k]!=ds(F0+timedelta(k)))
mask={s:sum(1<<k for k,d in enumerate(DAY) if d in v) for s,v in days.items()}
trips={k:t for k,t in trips.items() if mask.get(t['service_id'])}
# postoje
name={};pos={}
small={'I','W','NA','OD','DO','POD','PRZY','Z','IM.'}
def clean(n):
    n=n.replace('\xa0',' ').strip()
    if key=='gdansk': n=re.sub(r'\s+\d\d$','',n)
    n=re.sub(r'\s*\[tech\]|\s+n[żz]$|\s*\(n/ż\)|\s*N/Ż$','',n)
    if key=='olsztyn': n=re.sub(r'\s*\([^)]*\)$','',n)
    if len(n)>3 and n.upper()==n: n=' '.join(w if w in('FAT','PKP','ZOO','AWF','PKS') else w.lower() if w in small and i else '-'.join(p[:1]+p[1:].lower() for p in w.split('-')) for i,w in enumerate(n.split()))
    return n
for r in rd('stops.txt'): name[r['stop_id']]=clean(r['stop_name']);pos[r['stop_id']]=xy(float(r['stop_lon']),float(r['stop_lat']))
sec=lambda x:sum(int(p)*q for p,q in zip(x.split(':'),(3600,60,1)));st=C.defaultdict(list)
for r in rd('stop_times.txt'):
    if r['trip_id'] not in trips: continue
    p,d=r.get('pickup_type'),r.get('drop_off_type');tech=p=='1'==d or r['stop_id'].startswith('R-') or 'zajezdnia' in name.get(r['stop_id'],'').lower() and p=='1'==d
    if r['arrival_time']: st[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],sec(r['arrival_time']),sec(r['departure_time']),tech))
fr=C.defaultdict(list)
for r in rd('frequencies.txt'):
    if r['trip_id'] in trips: fr[r['trip_id']].append((sec(r['start_time']),sec(r['end_time']),int(r['headway_secs'])))
used={s[1] for l in st.values() for s in l if not s[4]}
# słupki → przystanki
grp={};G=[]
by=C.defaultdict(list)
for s in used: by[name[s]].append(s)
for n,l in by.items():
    left=set(l)
    while left:
        q=[left.pop()];g=list(q)
        while q:
            a=q.pop();m=[b for b in left if math.dist(pos[a],pos[b])<.3];left-=set(m);q+=m;g+=m
        for s in g: grp[s]=len(G)
        G.append([n,g])
# kształty
shp=C.defaultdict(list);want={t.get('shape_id') for t in trips.values()}-{None,''}
for r in rd('shapes.txt'):
    if r['shape_id'] in want: shp[r['shape_id']].append((int(r['shape_pt_sequence']),*xy(float(r['shape_pt_lon']),float(r['shape_pt_lat']))))
shp={k:[p[1:] for p in sorted(v)] for k,v in shp.items()}
def cum(P):
    o=[0]
    for a,b in zip(P,P[1:]): o.append(o[-1]+math.dist(a,b))
    return o
def proj(P,cu,q,lo=0,hi=1e9):
    best=(1e9,0,None)
    for i in range(len(P)-1):
        if cu[i+1]<lo or cu[i]>hi: continue
        a,b=P[i],P[i+1];dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/l)) if l else 0
        s=cu[i]+t*(cu[i+1]-cu[i])
        if s<lo-1e-6: t=min(1,(lo-cu[i])/max(1e-9,cu[i+1]-cu[i]));s=lo
        c=(a[0]+dx*t,a[1]+dy*t);d=math.dist(c,q)
        if d<best[0]-1e-9: best=(d,s,c)
    return best
# tory z OpenStreetMap, gdy rozkład nie ma kształtów
X=[p[0] for p in pos.values()];Y=[p[1] for s,p in pos.items() if s in used];X=[pos[s][0] for s in used];bb=(min(X)-2,min(Y)-2,max(X)+2,max(Y)+2)
gr=C.defaultdict(list);segl=[]
def graph():
    for l in pickle.load(open('tracks.pkl','rb')):
        P=[xy(*p) for p in l]
        if not(bb[0]<P[0][0]<bb[2] and bb[1]<P[0][1]<bb[3]): continue
        for a,b in zip(P,P[1:]):
            a=tuple(round(c,4) for c in a);b=tuple(round(c,4) for c in b);d=math.dist(a,b)
            if d: gr[a].append((b,d));gr[b].append((a,d));segl.append((a,b))
RC={}
def rail(s,t):
    if (s,t) in RC: return RC[s,t]
    if not gr: graph()
    nd=list(gr);A=[(math.dist(p,pos[s])*3,p) for p in nd if math.dist(p,pos[s])<.09];B={p:math.dist(p,pos[t])*3 for p in nd if math.dist(p,pos[t])<.09}
    if not A or not B: RC[s,t]=None;return None
    D={};h=[(d,p,None) for d,p in A];heapq.heapify(h);res=None;lim=math.dist(pos[s],pos[t])*2.5+1
    best=1e9;end=None
    while h:
        d,p,f=heapq.heappop(h)
        if p in D: continue
        if d>=best or d>lim: break
        D[p]=f
        if p in B and d+B[p]<best: best=d+B[p];end=p
        for q,w in gr[p]:
            if q not in D: heapq.heappush(h,(d+w,q,p))
    if end: 
        res=[]
        while end: res.append(end);end=D[end]
        res=res[::-1]
    RC[s,t]=res;return res
PAT={};bad=C.Counter()
def line_of(ids,sh):
    if sh in shp and len(shp[sh])>1: return shp[sh]
    k=tuple(ids)
    if k in PAT: return PAT[k]
    o=[]
    for a,b in zip(ids,ids[1:]):
        r=rail(a,b)
        if not r: bad[name[a],name[b]]+=1;r=[pos[a],pos[b]]
        o+=[p for p in r if not o or p!=o[-1]]
    PAT[k]=o;return o
runs=C.defaultdict(C.Counter);V={}
for t,l in st.items():
    l.sort()
    while l and l[0][4]: l.pop(0)
    while l and l[-1][4]: l.pop()
    l=[s for s in l if not s[4]]
    if key=='lodz': # zjazd do zajezdni bez postojów po drodze
        while len(l)>1 and l[1][2]-l[0][3]>540: l.pop(0)
        while len(l)>1 and l[-1][2]-l[-2][3]>540: l.pop()
    st[t]=l
# pętla obok ulicy: słupki, na których kursy się zaczynają lub kończą, i osobno te, przez które tylko przejeżdżają
endw=C.Counter();thru=C.Counter();split=[]
for t,l in st.items():
    if len(l)<2: continue
    w=bin(mask[trips[t]['service_id']]).count('1')
    for i,s in enumerate(l): (endw if i in(0,len(l)-1) else thru)[s[1]]+=w
# dwie grupy słupków w jednym zespole: rozdziel, gdy są linie kursujące w obie strony tylko przy jednej i ich tor omija drugą
geo=[]
if key!='bus':
    vis=C.defaultdict(C.Counter);seen=set();pth={}
    for t,l in st.items():
        ids=tuple(s[1] for s in l);no=routes[trips[t]['route_id']];w=bin(mask[trips[t]['service_id']]).count('1');k=(no,ids)
        if len(ids)<2: continue
        for s in set(ids): vis[s][k]+=w
        pth.setdefault(k,trips[t].get('shape_id'))
    for g in range(len(G)):
        n,ss=G[g];wt={s:sum(vis[s].values()) for s in ss};ss=[s for s in ss if wt[s]]
        if len(ss)<3: continue
        i,j=max(((a,b) for a in ss for b in ss if a<b),key=lambda q:math.dist(pos[q[0]],pos[q[1]]));A=[s for s in ss if math.dist(pos[s],pos[i])<=math.dist(pos[s],pos[j])]
        for _ in range(8):
            B=[s for s in ss if s not in A];ca,cb=[tuple(sum(pos[s][q]*wt[s] for s in l)/sum(wt[s] for s in l) for q in(0,1)) for l in(A,B)]
            N_=[s for s in ss if math.dist(pos[s],ca)<=math.dist(pos[s],cb)]
            if N_==A or not N_ or len(N_)==len(ss): break
            A=N_
        B=[s for s in ss if s not in A]
        if math.dist(ca,cb)<.055: continue
        best=0
        for U,O,cu_,co in((A,B,ca,cb),(B,A,cb,ca)):
            lu=C.defaultdict(set);lw=C.Counter();lo={k[0] for s in O for k,w in vis[s].items() if w>100}
            for s in U:
                for k,w in vis[s].items():
                    if k[0] not in lo: lu[k[0]].add(s);lw[k[0]]+=w
            for no in lu:
                if len(lu[no])<2 or lw[no]<300: continue
                k=max((k for s in U for k in vis[s] if k[0]==no),key=lambda k:sum(vis[s][k] for s in U));P=line_of(k[1],pth[k]);d=proj(P,cum(P),co)[0]
                if d>.045: best=max(best,d)
        if not best: continue
        es=lambda l:sum(endw[s] for s in l)/sum(endw[s]+thru[s] for s in l);a=max((A,B),key=es);e=es(a)
        if e<.2 or es(B if a is A else A)>.1: continue
        G[g][1]=[s for s in G[g][1] if s not in a]
        for s in a: grp[s]=len(G)
        G.append([n+' (pętla)' if e and 'pętla' not in n.lower() else n,a]);geo.append((round(best*1000),n,bool(e)))
    print(key,'rozdzielone po torach',sorted(geo)[::-1])
for g in range(len(G)):
    n,ss=G[g];a=[s for s in ss if endw[s]>thru[s]];b=[s for s in ss if s not in a and thru[s]]
    if not a or not b: continue
    ce=lambda l,w:tuple(sum(pos[s][i]*w[s] for s in l)/sum(w[s] for s in l) for i in(0,1))
    d=math.dist(ce(a,endw),ce(b,thru));wa,wb=sum(endw[s] for s in a),sum(thru[s] for s in b)
    if d<(.06 if key=='bus' else .045) or min(wa,wb)<.04*(wa+wb): continue
    G[g][1]=[s for s in ss if s not in a]
    for s in a: grp[s]=len(G)
    G.append([n if 'pętla' in n.lower() else n+(' (końcowy)' if key=='bus' else ' (pętla)'),a]);split.append((round(d*1000),n))
import os,json
SF=f'out/{key}_slupki.json';OLD=json.load(open(SF)) if key=='bus' and os.path.exists(SF) else []
for l in OLD:
    l=[s for s in l if s in grp]
    for g in {grp[s] for s in l}:
        a=[s for s in l if grp[s]==g]
        if len(a)==len(G[g][1]): continue
        G[g][1]=[s for s in G[g][1] if s not in a]
        for s in a: grp[s]=len(G)
        G.append([G[g][0],a])
print(key,'rozdzielone pętle',len(split),sorted(split)[::-1][:40])
for t,l in st.items():
    if len(l)<2: continue
    m=[]
    for s in l: # ten sam przystanek dwa razy pod rząd = jeden
        g=grp[s[1]]
        if m and m[-1][0]==g: m[-1][3]=s[3];continue
        m.append([g,s[1],s[2],s[3]])
    if len(m)<2: continue
    q=tuple(x[0] for x in m);no=routes[trips[t]['route_id']];off=[(x[3] if i<len(m)-1 else x[2])//60 for i,x in enumerate(m)]
    ks=(no,q)
    if ks not in V: V[ks]=([x[1] for x in m],trips[t].get('shape_id'))
    k=(no,q,tuple(b-a for a,b in zip(off,off[1:])));M=mask[trips[t]['service_id']]
    if t in fr:
        for a,b,hw in fr[t]:
            while a<b: runs[k][a//60]|=M;a+=hw
    else: runs[k][off[0]]|=M
# środek przystanku przyciągnięty do torów
BP={}
def one(a): # ten sam układ słupków i kształt = jedno liczenie
    return a
cen=[(sum(pos[s][0] for s in g)/len(g),sum(pos[s][1] for s in g)/len(g)) for _,g in G];near=C.defaultdict(list);pre={}
for (no,q),(ids,sh) in V.items():
    P=line_of(ids,sh);cu=cum(P);at=0;o=[]
    for s in ids:
        d,p,c=proj(P,cu,pos[s],at,at+6);o.append(p);at=p
    pre[no,q]=(P,cu,o)
    for g,p in zip(q,o):
        if len(near[g])<(40 if key=='bus' else 400): near[g].append((P,cu,p))
snap=[]
for g,(n,ss) in enumerate(G):
    c=cen[g];cand=[];sh={}
    for P,cu,p in near[g]:
        d,s,e=proj(P,cu,c,p-.25,p+.25);sh[id(P)]=(P,cu,p)
        if e: cand.append((d,e))
    cand=[e for d,e in sorted(cand)[:12]];l=list(sh.values())[:25]
    snap.append(min(cand,key=lambda e:sum(min(.15,proj(P,cu,e,p-.25,p+.25)[0]) for P,cu,p in l)+.2*math.dist(e,c)) if cand else c)
shared={};zone=C.defaultdict(set)
if key=='bus': # przystanek tramwajowy o tej samej nazwie = ten sam punkt na mapie
    tw=C.defaultdict(list)
    for j,(n,p) in enumerate(pickle.load(open('out/warszawa.pkl','rb'))['G']): tw[n].append((j,p))
    for g,(n,ss) in enumerate(G):
        c=min(((math.dist(p,cen[g]),j,p) for j,p in tw.get(n,[])),default=None)
        if n.endswith(' (końcowy)'): c=min(((math.dist(p,cen[g]),j,p) for m in(n[:-10],n[:-10]+' (pętla)') for j,p in tw.get(m,[]) if math.dist(p,cen[g])<.06),default=None)
        elif not c: c=min(((math.dist(p,cen[g]),j,p) for j,p in tw.get(n+' (pętla)',[]) if math.dist(p,cen[g])<.06),default=None)
        if c and c[0]<.35 and c[1] not in shared.values(): shared[g]=c[1];snap[g]=c[2]
    # słupki, obok których punkt przystanku nie leży na drodze autobusu: osobny punkt o tej samej nazwie
    NP=C.defaultdict(dict);W=C.Counter()
    for (no,q,tm),c in runs.items(): W[no,q]+=sum(bin(v).count('1') for v in c.values())
    for k,(ids,sh) in V.items():
        P,cu,o=pre[k]
        for s,p in zip(ids,o):
            e=NP[s].setdefault((id(P),round(p,2)),[P,cu,p,0]);e[3]+=W[k]
    new=[];wyk=[]
    for g,(n,ss) in enumerate(G):
        off=[]
        for s in ss:
            l=sorted(((proj(P,cu,snap[g],p-.25,p+.25)[0],w) for P,cu,p,w in NP[s].values()));t=sum(w for _,w in l);a=0;med=0
            for d,w in l:
                a+=w
                if a>=t/2: med=d;break
            if l and med>.05 and math.dist(snap[g],pos[s])>.05: off.append((s,med,t))
        if not off or len(off)==len(ss) and g not in shared: continue
        off.sort(key=lambda x:-x[2]);left=[x[0] for x in off]
        while left:
            c=[s for s in left if math.dist(pos[s],pos[left[0]])<.12];left=[s for s in left if s not in c]
            if len(c)<len(ss) or g in shared: new.append(c);wyk.append((round(max(x[1] for x in off if x[0] in c)*1000),n))
    print('nowe słupki osobno',len(new),sorted(wyk)[::-1][:30],[w for w in wyk if 'Włochy' in w[1]]);json.dump(OLD+new,open(SF,'w'))
    zi={r['stop_id']:r['zone_id'] for r in rd('stops.txt')};zone={g:{zi[x] for x in ss} for g,(n,ss) in enumerate(G)}
E={}
def dp(P,tol):
    if len(P)<3: return P
    a,b=P[0],P[-1];dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;m=(0,0)
    for i in range(1,len(P)-1):
        t=max(0,min(1,((P[i][0]-a[0])*dx+(P[i][1]-a[1])*dy)/l)) if l else 0;m=max(m,(math.dist(P[i],(a[0]+dx*t,a[1]+dy*t)),i))
    return [a,b] if m[0]<tol else dp(P[:m[1]+1],tol)[:-1]+dp(P[m[1]:],tol)
weight=C.Counter()
for (no,q,tm),c in runs.items(): weight[no,q]+=sum(bin(v).count('1') for v in c.values())
far=0
for (no,q),(P,cu,o) in sorted(pre.items(),key=lambda x:-weight[x[0]]):
    s=[proj(P,cu,snap[g],p-.25,p+.25)[1] for g,p in zip(q,o)]
    for i,(u,v) in enumerate(zip(q,q[1:])):
        k=(min(u,v),max(u,v))
        if k in E: continue
        a,b=s[i],s[i+1]
        if b<=a: a,b=o[i],max(o[i+1],o[i]);
        mid=[p for p,x in zip(P,cu) if a+.012<x<b-.012];L=dp([snap[u],*mid,snap[v]],.0025);st_=math.dist(snap[u],snap[v]);ln=cum(L)[-1]
        if ln>st_*3+.6: far+=1
        E[k]=L if u<v else L[::-1]
used_g={g for _,q,_ in runs for g in q}
cnt=C.Counter()
for (no,q,tm),c in runs.items():
    for g in q: cnt[g]+=sum(bin(v).count('1') for v in c.values())/N
pickle.dump(dict(G=[(n,snap[i]) for i,(n,_) in enumerate(G)],E=E,runs={k:dict(v) for k,v in runs.items()},cnt=cnt,sub=sub,shared=shared,zone=dict(zone)),open(f'out/{key}.pkl','wb'))
sp=max((max(math.dist(pos[s],snap[i]) for s in g),n) for i,(n,g) in enumerate(G))
print(key,'linie',len(set(k[0] for k in runs)),'przyst',len(G),'odcinki',len(E),'przebiegi',len(V),'wzorce',len(runs),'odjazdy',sum(len(v) for v in runs.values()),'kursów śr/dzień',round(sum(weight.values())/N),'dni zastępcze',sub,'najdalszy słupek km',round(sp[0],2),sp[1],'dziwne',far,'bez torów',list(bad.items())[:5])
print('  ',key,'źródłowe dni',' '.join(f'{(F0+timedelta(k)).day}<{d[4:]}:{use[d]}' if ds(F0+timedelta(k))!=d else f'{(F0+timedelta(k)).day}:{use[d]}' for k,d in enumerate(DAY)))
