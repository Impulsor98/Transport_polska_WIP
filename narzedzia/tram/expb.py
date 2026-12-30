# niezależnie od city.py: odjazdy autobusów prosto z GTFS, 30.12 od 8:10; słupki zespołu łączone po nazwie
import zipfile,csv,io,json,random,collections as C
z=zipfile.ZipFile('../tram/z/warsaw.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))
R={r['route_id']:r['route_short_name'] for r in rd('routes.txt') if r['route_type']=='3'};A={r['service_id'] for r in rd('calendar_dates.txt') if r['date']=='20261230' and r['exception_type']=='1'}
T={t['trip_id']:R[t['route_id']] for t in rd('trips.txt') if t['route_id'] in R and t['service_id'] in A};N={s['stop_id']:s['stop_name'] for s in rd('stops.txt')}
tram={json.dumps(x[0]) for x in ()};s=open('/home/user/mapa-kolejowa/buses.js').read();B=json.loads(s[s.index('self.BUS=')+9:s.rindex(';')]);random.seed(7);cn=C.Counter(x[0] for x in B['st']);nm={n for n in cn if cn[n]==1}
last={};L=[]
for r in rd('stop_times.txt'):
    t=r['trip_id']
    if t in T:
        q=int(r['stop_sequence']);L.append((t,q,r['stop_id'],r['departure_time'],r['pickup_type'],r['drop_off_type']));last[t]=max(last.get(t,0),q)
o=C.defaultdict(set)
for t,q,s,d,p,f in L:
    n=N[s]
    if n in nm and q<last[t]:h,m=map(int,d.split(':')[:2]);o[n].add((h*60+m,T[t]))
out=[]
for n in random.sample(sorted(n for n in o if len([1 for a in o[n] if a[0]>=490])>5),70): out.append(['warszawa',n,[f'{a//60:02d}:{a%60:02d} {l}' for a,l in sorted(o[n]) if a>=490][:6]])
open('../tram/expb.txt','w').write(json.dumps(out,ensure_ascii=False))
