import pickle,json,re,math,collections as C,heapq
Z=pickle.load(open('tt2.pkl','rb'));ST=Z['ST'];info=Z['info'];T=Z['T'];RTE=Z['RTE'];paths=Z['paths'];key=Z['key'];adj=Z['adj'];L=Z['L']
import sys;sys.argv=['x']
src=open('tt1.py').read().split("used=C.Counter()")[0];exec(src.split("t=open(")[0]);
dates=C.defaultdict(set)
for pre,zz in(('',z),('W',w)):
    for r in R('calendar_dates.txt',zz): dates[pre+r['service_id']].add(r['date'])
FEED=list(R('feed_info.txt'))[0];F0,F1=FEED['feed_start_date'],FEED['feed_end_date']
from datetime import date,timedelta
d=date(int(F0[:4]),int(F0[4:6]),int(F0[6:]))+timedelta(14)
while d.weekday()!=2: d+=timedelta(1)
WZ=d.strftime('%Y%m%d');print('dzień wzorcowy',WZ)
def dij(a,b):
    h=[(0,a)];S={a:0};P={}
    while h:
        x,v=heapq.heappop(h)
        if v==b:
            r=[v]
            while r[-1]!=a: r.append(P[r[-1]])
            return x,r[::-1]
        for u,e in adj[v].items():
            n=x+L[e]
            if n<S.get(u,1e9): S[u]=n;P[u]=v;heapq.heappush(h,(n,u))
    return 1e9,None
dd=lambda a,b:math.hypot(ST[a][1]-ST[b][1],ST[a][2]-ST[b][2])
NB=C.defaultdict(C.Counter)
for t,q in info.items():
    for a,b in [(n,n+1) for n in range(len(q)-1)]+[(n+1,n) for n in range(len(q)-1)]:
        if ST[q[a][0]][3]&32 and not ST[q[b][0]][3]&32: NB[q[a][0]][q[b][0]]+=1
fh={};fe=set();AB=Z['AB'];GL=C.defaultdict(set)
for (a,f),p in AB.items(): GL[f].add(p[-1])
for f,nb in NB.items():
    for a in nb:
        if (a,f) in AB: p=list(AB[(a,f)])
        else: # autobus albo brak kształtu: najbliższe znane wyjście z kraju
            p=min(((x+dd(g,f)*1.3,q) for g in GL[f]|{a} for x,q in [dij(a,g)] if q),key=lambda z:z[0])[1]
        fh[(a,f)]=p+[f];fe.add((p[-1],f))
print('zagr.',[(ST[a][0],ST[f][0]) for a,f in fe])
hops=[];hi={};seq=[];si={};pats=C.defaultdict(dict);ag=[];AN={r['agency_id']:r['agency_name'] for r in R('agency.txt')};AN['WKD']='Warszawska Kolej Dojazdowa';stopn=C.Counter();railedge=C.Counter()
def hop(p):
    p=tuple(p)
    if p in hi: return hi[p]
    if p[::-1] in hi: return -hi[p[::-1]]-1
    hi[p]=len(hops);hops.append(p);return hi[p]
DI={(date(int(F0[:4]),int(F0[4:6]),int(F0[6:]))+timedelta(i)).strftime('%Y%m%d'):i for i in range(31)};assert max(DI)>=F1
NZ=[''];NI={'':0}
def naz(tr):
    n=re.sub(r'\s*\(.*?\)','',tr.get('trip_short_name') or '').strip()
    if n not in NI: NI[n]=len(NZ);NZ.append(n)
    return NI[n]
for t,q in info.items():
    tr=T[t];ds={d for d in dates[tr['service_id']] if F0<=d<=F1}
    if not ds: continue
    rt=RTE[tr['route_id']];rail=1 if not rt[3] else 0
    k=key[t];core=[x for x in q if not ST[x[0]][3]&32]
    pp=(paths.get((k,1)) if rail and (k,1) in paths and not tr['pre'] else paths.get((k,0))) or paths.get((k,1)) or []
    hs=[];tm=[];ci=0;t0=prev=int(q[0][2])
    for a,b in zip(q,q[1:]):
        fa,fb=ST[a[0]][3]&32,ST[b[0]][3]&32
        if fa and fb: p=[a[0],b[0]];fe.add((a[0],b[0]) if len(NB[a[0]])>=len(NB[b[0]]) or b[0] not in NB else (b[0],a[0]))
        elif fa: p=fh[(b[0],a[0])][::-1]
        elif fb: p=fh[(a[0],b[0])]
        else: p=pp[ci];ci+=1
        hs.append(hop(p));ar=max(prev+1,int(b[1]));de=max(ar,int(b[2]));tm+=[ar-prev,de-ar];prev=de
        if rail:
            for u,v in zip(p,p[1:]): railedge[(min(u,v),max(u,v))]+=1
    if rail:
        for x in q: stopn[x[0]]+=1
    tm.pop();hs=tuple(hs)
    if hs not in si: si[hs]=len(seq);seq.append(hs)
    a=rt[0]
    if a not in ag: ag.append(a)
    nm=rt[1]
    if nm.startswith('ZKA'): nm=nm[3:].strip()
    if tr.get('plk_category_code','')[:3] in('EC/','EN/'): nm=tr['plk_category_code'][:2]
    x=pats[(ag.index(a),nm,0 if rail else 1,si[hs])].setdefault(tuple(tm),[0,0,'',set(),C.Counter()])
    x[0]+=WZ in ds;x[3]|=ds;kk=(t0,naz(tr));x[4][kk]|=sum(1<<DI[d] for d in ds);x[1]=max(x[1],len(ds));x[2]=x[2] or tr.get('plk_train_name','')
print('Ulrychów postoje',stopn[[i for i,s in enumerate(ST) if s[0]=='Warszawa Ulrychów'][0]])
out=[];tot=0
import datetime
# zwykły dzień roboczy: poniedziałek-piątek bez świąt. Pociąg regularny kursuje w co najmniej 5 takich dni.
work=lambda d:datetime.date(int(d[:4]),int(d[4:6]),int(d[6:])).weekday()<5 and d[4:] not in('0101','0106','1224','1225')
for (a,n,b,s),v in pats.items():
    allv=v;days=set().union(*(x[3] for x in v.values()));reg=sum(map(work,days))>=5
    keep=sorted(v,key=sum);tr=[[y for (a0,n0),m in sorted(v[t][4].items()) for y in(a0,m,n0)] for t in keep]
    c=sum(x[0] for x in v.values());tot+=len(keep);v=allv;out.append([a,n,b,s,c,max(x[1] for x in v.values()),next((x[2] for x in v.values() if x[2]),''),list(map(list,keep)),0 if reg else sorted(d[4:] for d in days),tr])
print('hopy',len(hops),'sekw',len(seq),'grupy',len(out),'wzorce',tot,'nazwy',collections.Counter(o[1] for o in out).most_common(200) if 0 else C.Counter((ag[o[0]],o[1]) for o in out).most_common(40))
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
RJ=dict(od=F0,do=F1,wz=WZ,ag=[[a,AN.get(a,a)] for a in ag],hops=hops,seq=seq,poc=out,naz=NZ)
open('/home/user/mapa-kolejowa/trains.js','w').write('// Rozkład: PKP PLK i Koleje Mazowieckie, WKD; opracowanie GTFS: Mikołaj Kuranowski (mkuran.pl/gtfs), pobrano '+FEED['feed_version'][:10]+'\nself.RJ='+js(RJ)+';\nif(self.onRJ)self.onRJ();\n')
# --- mapa: łączniki, zagranica, statusy
t=open('base.js').read();head=t[:t.index('{')];t=t[t.index('{'):t.rindex('}')+1];D=json.loads(re.sub(r',\s*([}\]])',r'\1',t))
N0=len(D['stations']);D['stations']=[list(s) for s in ST];lid={l[0]:i for i,l in enumerate(D['lines'])}
D['lines']+= [['','Łączniki torów','#7C8590',0,'l'],['','Połączenia zagraniczne','#7C8590',0,'z']];LK,ZG=len(D['lines'])-2,len(D['lines'])-1
S=[]
for l,s,n,ids in D['segs']:
    p=[i if i>=0 else -i-1 for i in ids]
    if s!='u': S.append([l,s,n,ids]);continue
    cur=[ids[0]];cs=None
    for a,b,rb in zip(p,p[1:],ids[1:]):
        st='a' if railedge[(min(a,b),max(a,b))] else 'u'
        if cs and st!=cs: S.append([l,cs,0 if cs=='a' else n,cur]);cur=[cur[-1]]
        cs=st;cur.append(rb)
    S.append([l,cs,0 if cs=='a' else n,cur])
ex=[]
for k,g in Z['geo'].items():
    if not railedge[k]: continue
    l=next((Z['LOF'][v] for v in k if v in Z['LOF']),None);sg=[lid[l] if l else LK,'a',0,list(k)];ex.append(sg);D['lines'][sg[0]][3]+=round(L[adj[k[0]][k[1]]])
    x,y=round(ST[k[0]][1]*100),round(ST[k[0]][2]*100);o=[]
    for u,v in g[1:-1]: u=round(u*100);v=round(v*100);o+=[u-x,v-y];x,y=u,v
    D['tracks'][f'{k[0]},{k[1]}']=o
real={}
RP={ff:v for (g,ff),v in Z['FE'].items()}
pos=lambda i:RP[i][1:3] if i in RP else ST[i][1:3]
for k in {(min(a,f),max(a,f)) for a,f in fe}:
    ex.append([ZG,'a',0,list(k)]);u,v=pos(k[0]),pos(k[1]);real[f'{k[0]},{k[1]}']=round(math.hypot(u[0]-v[0],u[1]-v[1])*1.2)
D['notes']=[('Według rozkładu pierwsze pociągi zatrzymają się w Ulrychowie 16.01.2027' if 'Ulrychów' in n else n) for n in D['notes']];D['segs']=ex+S;D['far']=real;D['alias']=Z['ALIAS']
new=[]
for i,s in enumerate(D['stations']):
    if s[0]=='Warszawa Ulrychów': continue
    if stopn[i] and not s[3]&1: s[3]=(s[3]|1)&~8;new.append(s[0])
print('nowe czynne',new);no=[s[0] for i,s in enumerate(D['stations']) if s[3]&1 and not stopn[i] and s[0]];print('bez pociągów',len(no),no)
km=C.Counter()
for l,s,n,ids in S:
    if s=='a':
        for a,b in zip(ids,ids[1:]):
            a=a if a>=0 else -a-1;b=b if b>=0 else -b-1
            if not railedge[(min(a,b),max(a,b))]: km[D['lines'][l][0]+' '+D['lines'][l][1]]+=round(L[adj[a][b]],1)
print('czynne bez pociągów',km.most_common(70))
D['lines']=[l if i<len(D['lines'])-2 else l for i,l in enumerate(D['lines'])]
open('/home/user/mapa-kolejowa/data.js','w').write('// Wygenerowane: punkty i statusy PKP PLK, rozkład PKP PLK / Koleje Mazowieckie / WKD, położenia OpenStreetMap / Overture Maps (ODbL)\nconst DATA={\n'+',\n'.join('"%s":%s'%(k,js(v)) for k,v in D.items())+'};\n')
