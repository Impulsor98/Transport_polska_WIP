import zipfile,csv,io,sys,glob,os,collections as C,datetime as D
for f in sorted(glob.glob('dl/*.zip')):
    try: z=zipfile.ZipFile(f)
    except Exception: print(f,'—');continue
    N={os.path.basename(n):n for n in z.namelist()};R=lambda n:list(csv.DictReader(io.TextIOWrapper(z.open(N[n]),'utf-8-sig'))) if n in N else []
    t=C.Counter(r['service_id'] for r in R('trips.txt'));d=C.Counter()
    for r in R('calendar.txt'):
        a=D.date(*map(int,(r['start_date'][:4],r['start_date'][4:6],r['start_date'][6:])));e=D.date(*map(int,(r['end_date'][:4],r['end_date'][4:6],r['end_date'][6:])))
        a=max(a,D.date(2026,12,20))
        while a<=min(e,D.date(2027,2,10)):
            if r[['monday','tuesday','wednesday','thursday','friday','saturday','sunday'][a.weekday()]]=='1': d[a.strftime('%Y%m%d')]+=t[r['service_id']]
            a+=D.timedelta(1)
    al=set()
    for r in R('calendar_dates.txt'):
        al.add(r['date']);d[r['date']]+=t[r['service_id']]*(1 if r['exception_type']=='1' else -1)
    s=R('stops.txt');print(f[3:-4],[a['agency_name'][:40] for a in R('agency.txt')][:4],'linie',len(R('routes.txt')),'przyst',len(s),'kształty','shapes.txt' in N,C.Counter(r['route_type'] for r in R('routes.txt')),'wyj.',min(al,default=''),max(al,default=''),'\n   ',' '.join(f"{x[4:]}:{d[x]}" for x in sorted(d) if '20261228'<=x<='20270111'))
