import json,csv,io,zipfile,math,re,collections as C
from datetime import date,timedelta
P='/home/user/mapa-kolejowa/';z=zipfile.ZipFile('../gtfs/metro/warsaw.zip')
R=lambda n:csv.DictReader(io.TextIOWrapper(z.open(n),'utf-8-sig'))
KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
s=open(P+'data.js').read();i,j=s.index('{'),s.rindex('}')+1;D=json.loads(re.sub(r',\s*([}\]])',r'\1',s[i:j]))
t=open(P+'trains.js').read();a=t.index('self.RJ=')+8;b=t.index(';\nif');J=json.loads(t[a:b])
assert not any(l[4]=='m' for l in D['lines']),'metro już dodane'
trips={r['trip_id']:r for r in R('trips.txt') if r['route_id'] in('M1','M2')};stops={r['stop_id']:r for r in R('stops.txt')}
seq=C.defaultdict(list)
with z.open('stop_times.txt') as f:
    h=f.readline().decode('utf-8-sig').strip().split(',')
    for l in f:
        if l[:1]==b'M':
            r=dict(zip(h,l.decode().strip().split(',')));seq[r['trip_id']].append(r)
shp=C.defaultdict(list);want={r['shape_id'] for r in trips.values()}
for r in R('shapes.txt'):
    if r['shape_id'] in want: shp[r['shape_id']].append((int(r['shape_pt_sequence']),*xy(float(r['shape_pt_lon']),float(r['shape_pt_lat'])),float(r.get('shape_dist_traveled') or 0)))
days=C.defaultdict(set)
for r in R('calendar_dates.txt'): days[r['service_id']].add(r['date'])
F0=date(int(J['od'][:4]),int(J['od'][4:6]),int(J['od'][6:]));N=(date(int(J['do'][:4]),int(J['do'][4:6]),int(J['do'][6:]))-F0).days+1;DAY=[(F0+timedelta(k)).strftime('%Y%m%d') for k in range(N)]
cov={d for v in trips.values() for d in days[v['service_id']]};print('dni bez metra',[d for d in DAY if d not in cov])
last=max(cov)
def mask(svc):
    m=0
    for k,d in enumerate(DAY):
        e=d
        while e>last: x=date(int(e[:4]),int(e[4:6]),int(e[6:]))-timedelta(7);e=x.strftime('%Y%m%d')
        if e in days[svc]: m|=1<<k
    return m
sec=lambda x:sum(int(p)*q for p,q in zip(x.split(':'),(3600,60,1)))
name=lambda sid:re.sub(r'^Metro\s+','',stops[sid]['stop_name']);ix={};pos=C.defaultdict(list)
for l in seq.values():
    l.sort(key=lambda r:int(r['stop_sequence']))
    for r in l: q=stops[r['stop_id']];pos[name(r['stop_id'])].append(xy(float(q['stop_lon']),float(q['stop_lat'])))
for n,p in pos.items(): ix[n]=len(D['stations']);D['stations'].append(['Metro '+n,round(sum(x for x,_ in p)/len(p),3),round(sum(y for _,y in p)/len(p),3),1|64])
ag=len(J['ag']);J['ag'].append(['METRO','Metro Warszawskie']);freq=C.defaultdict(list)
for r in R('frequencies.txt'):
    if r['trip_id'] in trips: freq[r['trip_id']].append((sec(r['start_time']),sec(r['end_time']),int(r['headway_secs'])))
for no,col in(('M1','#1F4FD8'),('M2','#D0202E')):
    tr=[k for k,v in trips.items() if v['route_id']==no];tr.sort(key=lambda k:-len(seq[k]));m=seq[tr[0]];ids=[ix[name(r['stop_id'])] for r in m];S=sorted(shp[trips[tr[0]]['shape_id']])
    line=len(D['lines']);km=0;at=0
    for u,v in zip(ids,ids[1:]):
        A,B=(D['stations'][q][1:3] for q in(u,v));near=lambda c,lo:min(range(lo,len(S)),key=lambda k:math.hypot(S[k][1]-c[0],S[k][2]-c[1]))
        i0=near(A,at);i1=near(B,i0);at=i1;pts=[p[1:3] for p in S[i0+1:i1]]
        if u>v: pts=pts[::-1];A,B=B,A
        x,y=round(A[0]*100),round(A[1]*100);o=[]
        for p in pts:
            X,Y=round(p[0]*100),round(p[1]*100)
            if (X,Y)!=(x,y): o+=[X-x,Y-y];x,y=X,Y
        D['tracks'][f'{min(u,v)},{max(u,v)}']=o;full=[A,*pts,B];km+=sum(math.dist(p,q) for p,q in zip(full,full[1:]))
    f,l=(D['stations'][q][0] for q in(ids[0],ids[-1]));D['lines'].append([no,f'{f} - {l[6:]}',col,round(km),'m']);D['segs'].append([line,'a',0,ids])
    G=C.defaultdict(C.Counter)
    for k in tr:
        l=seq[k];q=tuple(ix[name(r['stop_id'])] for r in l);tm=[]
        for x,y in zip(l,l[1:]): tm+=[(sec(y['arrival_time'])-sec(x['departure_time']))//60,(sec(y['departure_time'])-sec(y['arrival_time']))//60]
        for a0,b0,h0 in freq[k]:
            c=a0
            while c<b0: G[(q,tuple(tm[:-1]))][c//60]|=mask(trips[k]['service_id']);c+=h0
    byq=C.defaultdict(list)
    for (q,tm),v in G.items(): byq[q].append((tm,v))
    wz=DAY.index(J['wz'])
    for q,l in byq.items():
        hs=[]
        for u,v in zip(q,q[1:]): J['hops'].append([u,v]);hs.append(len(J['hops'])-1)
        J['seq'].append(hs);n=sum(v>>wz&1 for _,c in l for v in c.values())
        J['poc'].append([ag,no,0,len(J['seq'])-1,n,N,'',[list(tm) for tm,_ in l],0,[[y for st,mk in sorted(c.items()) for y in(st,mk,0)] for _,c in l]]);print(no,D['stations'][q[0]][0],'→',D['stations'][q[-1]][0],n,'dziennie,',len(l),'wzorców',round(km,1),'km')
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
open(P+'data.js','w').write(s[:i]+'{\n'+',\n'.join(js(k)+':'+js(v) for k,v in D.items())+'\n}'+s[j:]);open(P+'trains.js','w').write(t[:a]+js(J)+t[b:])
