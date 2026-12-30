import sys,zipfile,csv,io,collections as C
n=sys.argv[1];z=zipfile.ZipFile(f'z/{n}.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig')) if f in z.namelist() else []
tr={r['route_id'] for r in rd('routes.txt') if r['route_type'] in('0','900')};T={t['trip_id']:t for t in rd('trips.txt') if t['route_id'] in tr}
u=set();k=0;ex=[]
for r in rd('stop_times.txt'):
    if r['trip_id'] in T:
        u.add(r['stop_id']);k+=1
        if len(ex)<2: ex.append(dict(r))
S=[s for s in rd('stops.txt') if s['stop_id'] in u]
print('##',n,'słupki',len(S),'nazwy',len({s['stop_name'] for s in S}),'postoje',k,'freq','frequencies.txt' in z.namelist(),'\n ',dict(S[0]),'\n ',ex[0],'\n ',next(iter(T.values())),'\n  ',list(rd('agency.txt'))[0].get('agency_name'),[s['stop_name'] for s in S[5:12]])
