import zipfile,csv,io,sys,collections as C,glob,os
for f in sys.argv[1:]:
    z=zipfile.ZipFile(f'z/{f}.zip');rd=lambda n:csv.DictReader(io.TextIOWrapper(z.open(n),'utf-8-sig')) if n in z.namelist() else iter(())
    A=[a['agency_name'] for a in rd('agency.txt')];R=list(rd('routes.txt'));S=list(rd('stops.txt'));T=list(rd('trips.txt'))
    zc=C.Counter(r['route_type'] for r in R)
    print('##',f,'przewoźnicy',A[:16],len(A),'typy',dict(zc),'kształty',bool([1 for t in T[:2000] if t.get('shape_id')]),'kursy',len(T))
    print('   linie',[(r['route_short_name'],(r.get('route_long_name')or'')[:40]) for r in R[:5]]);print('   przyst',[s['stop_name'] for s in S[::max(1,len(S)//7)]][:7])
