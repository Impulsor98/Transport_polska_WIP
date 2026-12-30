import zipfile,csv,io,glob
from datetime import date,timedelta
out=zipfile.ZipFile('z/poz.zip','w',zipfile.ZIP_DEFLATED);T={};cd=[]
for n,f in enumerate(sorted(glob.glob('z/pz_*.zip'))):
    z=zipfile.ZipFile(f);rd=lambda x:list(csv.DictReader(io.TextIOWrapper(z.open(x),'utf-8-sig')));w=f[5:-4].split('_');a,b=[date(int(x[:4]),int(x[4:6]),int(x[6:])) for x in w]
    tr={r['route_id']:r for r in rd('routes.txt') if r['route_type']=='0'}
    for k,r in tr.items(): T.setdefault('routes.txt',{})[k]=r
    ts=[dict(r,trip_id=f'{n}_'+r['trip_id'],service_id=f'{n}_'+r['service_id'],shape_id=f'{n}_'+r['shape_id']) for r in rd('trips.txt') if r['route_id'] in tr];ids={r['trip_id'] for r in ts};sh={r['shape_id'] for r in ts}
    for r in ts:T.setdefault('trips.txt',{})[r['trip_id']]=r
    L=T.setdefault('stop_times.txt',{})
    for r in csv.DictReader(io.TextIOWrapper(z.open('stop_times.txt'),'utf-8-sig')):
        t=f'{n}_'+r['trip_id']
        if t in ids:L[len(L)]=dict(r,trip_id=t)
    L=T.setdefault('shapes.txt',{})
    for r in rd('shapes.txt'):
        if f'{n}_'+r['shape_id'] in sh:L[len(L)]=dict(r,shape_id=f'{n}_'+r['shape_id'])
    for r in rd('stops.txt'):T.setdefault('stops.txt',{})[r['stop_id']]=r
    ex=rd('calendar_dates.txt')
    for r in rd('calendar.txt'):
        d=a
        while d<=b:
            s=d.strftime('%Y%m%d');e=[x['exception_type'] for x in ex if x['service_id']==r['service_id'] and x['date']==s]
            if (r['monday tuesday wednesday thursday friday saturday sunday'.split()[d.weekday()]]=='1' and '2' not in e) or '1' in e: cd.append(dict(service_id=f'{n}_'+r['service_id'],date=s,exception_type='1'))
            d+=timedelta(1)
T['calendar_dates.txt']=dict(enumerate(cd))
for f,d in T.items():
    s=io.StringIO();l=list(d.values());w=csv.DictWriter(s,list(l[0]),extrasaction='ignore');w.writeheader();w.writerows(l);out.writestr(f,s.getvalue())
out.close();print({f:len(d) for f,d in T.items()})
