import zipfile,csv,io,collections as C,sys
z=zipfile.ZipFile('z/warsaw.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))
R={r['route_id']:r['route_short_name'] for r in rd('routes.txt') if r['route_type']=='0'}
A=C.defaultdict(set)
for r in rd('calendar_dates.txt'):A[r['service_id']].add(r['date'])
T={t['trip_id']:t for t in rd('trips.txt') if t['route_id'] in R}
S={s['stop_id']:(s['stop_lat'],s['stop_lon'],s['stop_name']) for s in rd('stops.txt')}
last=C.Counter();L=[]
for r in rd('stop_times.txt'):
    t=r['trip_id']
    if t in T:
        q=int(r['stop_sequence']);last[t]=max(last[t],q)
        if r['stop_id'].startswith('4003'):L.append((t,q,r['stop_id'],r['pickup_type'],r['drop_off_type']))
c=C.Counter();first=C.defaultdict(lambda:9999)
for t,q,s,p,d in L:c[s,R[T[t]['route_id']],'koniec' if q==last[t] else 'start' if q<=1 else 'przez',p,d]+=len(A[T[t]['service_id']])
for k,v in sorted(c.items()):print(k,v,S[k[0]][:2])
