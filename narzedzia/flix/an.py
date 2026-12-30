import zipfile,csv,io,collections as C
z=zipfile.ZipFile('eu.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig')) if f in z.namelist() else iter(())
S={s['stop_id']:s for s in rd('stops.txt')};R={r['route_id']:r for r in rd('routes.txt')};T={t['trip_id']:t for t in rd('trips.txt')}
print(C.Counter(r['route_type'] for r in R.values()));print(C.Counter(s.get('stop_country') or s.get('stop_timezone') for s in S.values()).most_common(5))
pl=lambda s:48.95<float(s['stop_lat'])<54.9 and 14.05<float(s['stop_lon'])<24.2 and (s.get('stop_timezone')=='Europe/Warsaw')
P={i for i,s in S.items() if pl(s)};st=C.defaultdict(list)
for r in rd('stop_times.txt'): st[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],r['arrival_time'],r['departure_time'],r.get('pickup_type'),r.get('drop_off_type')))
use={t for t,l in st.items() if any(x[1] in P for x in l)};ps={x[1] for t in use for x in st[t] if x[1] in P};fs={x[1] for t in use for x in st[t] if x[1] not in P}
print('PL przystanki',len(P),'używane',len(ps),'zagraniczne',len(fs),'kursy',len(use),'linie',len({T[t]['route_id'] for t in use}),'krajowe kursy',sum(all(x[1] in P for x in st[t]) for t in use))
cal=list(rd('calendar.txt'));print('calendar',len(cal),min((c['start_date'] for c in cal),default=0),max((c['end_date'] for c in cal),default=0));cd=list(rd('calendar_dates.txt'));print('daty',len(cd),min((c['date'] for c in cd),default=0),max((c['date'] for c in cd),default=0),C.Counter(c['exception_type'] for c in cd))
print([(S[i]['stop_name'],S[i]['stop_lat'],S[i]['stop_lon'],S[i].get('stop_timezone')) for i in list(ps)[:12]])
ex=[(R[T[t]['route_id']]['route_short_name'],T[t].get('trip_headsign'),[(S[x[1]]['stop_name'],x[2],x[3],x[4],x[5]) for x in sorted(st[t])]) for t in list(use)[:3]];print(*ex,sep='\n')
