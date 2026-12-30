# Grudziądz: dopisuje rozkład linii 2 do trams.js / tramrj.js (idempotentnie)
import json,sys,collections as C
from datetime import date,timedelta
sys.path.insert(0,'/sciezka/robocza/gru')
import gtfs as g
A='/home/user/mapa-kolejowa/'
def wez(f,k):
    s=open(A+f,encoding='utf8').read();i=s.index('{',s.index(k+'='));o,n=json.JSONDecoder().raw_decode(s[i:]);return s[:i],o,s[i+n:]
h,T,e=wez('trams.js','self.TRAM');hr,R,er=wez('tramrj.js','self.TRJ')
ci=next(i for i,c in enumerate(T['cities']) if c[0]=='Grudziądz')
NR={g.F(s[0]):i for i,s in enumerate(T['st']) if s[3]==ci};NR[g.F('Dworcowa / Hallera')]=NR[g.F('Hallera / Dworcowa')]
F0=date(2026,12,29);DN=[F0+timedelta(i) for i in range(31)];N={i:n for (n,_,_),i in g.IDS.items()}
sasiad={(a,b) for q in T['tracks'] for u,v in [map(int,q.split(','))] for a,b in[(u,v),(v,u)]};obce=C.Counter()
M=C.defaultdict(lambda:C.defaultdict(int));PRZ=C.defaultdict(lambda:C.defaultdict(int))
for l,dn,z in g.TRIP:
    if l!='2':continue
    m=sum(1<<i for i,x in enumerate(DN) if (dn=='Y' if x==g.SY else dn!='Y' and g.typ(x) in dn))
    q=[];t=[]
    for a,s in z:
        i=NR[g.F(N[s])]
        if q and q[-1]==i:continue
        q.append(i);t.append(a)
    for a,b in zip(q,q[1:]):
        if (T['n']+a,T['n']+b) not in sasiad and (a,b) not in sasiad:obce[(T['st'][a][0],T['st'][b][0])]+=1
    PRZ[tuple(q),tuple(b-a for a,b in zip(t,t[1:]))][t[0]]|=m
print('pary bez wspólnego toru',dict(obce));mi={m:i for i,m in enumerate(R['masks'])};wz=15
def mask(m):
    if m not in mi:mi[m]=len(R['masks']);R['masks'].append(m)
    return mi[m]
R['runs']=[r for r in R['runs'] if r[0]!=ci];B=C.defaultdict(list)
for (q,tm),c in PRZ.items():B[q].append((tm,c))
for q,L in B.items():
    pt=[];n=0
    for tm,c in sorted(L,key=lambda x:-len(x[1])):
        o=[];last=0
        for t,m in sorted(c.items()):o+=[t-last,mask(m)];last=t;n+=m>>wz&1
        pt.append([''.join('0123456789abcdefghijklmnopqrstuvwxyz'[v] for v in tm),o])
    R['runs'].append([ci,'2',n,list(q),pt])
print('kursów w dzień roboczy',sum(r[2] for r in R['runs'] if r[0]==ci),'przebiegi',len(B))
if '--zapisz' in sys.argv:
    T['cities'][ci][3]=0
    for l in T['lines']:
        if l[2]==ci:l[0]='2'
    J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'));open(A+'trams.js','w',encoding='utf8').write(h+J(T)+e);open(A+'tramrj.js','w',encoding='utf8').write(hr+J(R)+er)
