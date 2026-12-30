# niezależnie od city.py: najbliższe odjazdy 2.01.2027 (sobota) i 30.12 od 8:10 prosto z GTFS
import zipfile,csv,io,sys,json,random,collections as C,re
from cfg import CITY
k=sys.argv[1];z=zipfile.ZipFile(f'z/{CITY[k]["feed"]}.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig')) if f in z.namelist() else iter(())
R={r['route_id']:r['route_short_name'].lstrip('T') if k=='gzm' else r['route_short_name'] for r in rd('routes.txt') if r['route_type'] in('0','900')}
D='20261230';wd='wednesday';A={r['service_id'] for r in rd('calendar.txt') if r['start_date']<=D<=r['end_date'] and r[wd]=='1'}
for r in rd('calendar_dates.txt'):
    if r['date']==D:(A.add if r['exception_type']=='1' else A.discard)(r['service_id'])
T={t['trip_id']:R[t['route_id']] for t in rd('trips.txt') if t['route_id'] in R and t['service_id'] in A};N={s['stop_id']:s['stop_name'] for s in rd('stops.txt')}
S=C.defaultdict(list)
for r in rd('stop_times.txt'):
    if r['trip_id'] in T:S[r['trip_id']].append((int(r['stop_sequence']),N[r['stop_id']],r['departure_time'],r['pickup_type'] if 'pickup_type' in r else '0'))
o=C.defaultdict(set)
for t,l in S.items():
    l.sort()
    for q in l[:-1]:
        if q[3]!='1' or 1:
            h,m=q[2].split(':')[:2];n=re.sub(r'\s+\d\d$','',q[1]) if k=='gdansk' else q[1]
            o[n].add((int(h)*60+int(m),T[t]))
names=sorted(n for n in o if '[' not in n and 'nż' not in n and n.upper()!=n and '(' not in n);random.seed(4);out=[]
for n in random.sample(names,4):
    out.append([k,n,[f'{a//60:02d}:{a%60:02d} {l}' for a,l in sorted(o[n]) if a>=490][:6]])
print(json.dumps(out,ensure_ascii=False))
