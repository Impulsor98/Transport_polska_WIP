import zipfile,csv,io,collections as C
for n in('pt','wkd','ng'):
    try: z=zipfile.ZipFile(f'new/{n}.zip')
    except Exception as e: print(n,e);continue
    R=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig')) if f in z.namelist() else []
    print('==',n,list(R('feed_info.txt')),[a['agency_name'] for a in R('agency.txt')],list(z.namelist()))
    T=C.Counter(r['service_id'] for r in R('trips.txt'));d=C.Counter()
    for r in R('calendar_dates.txt'):
        if r['exception_type']=='1': d[r['date']]+=T[r['service_id']]
    print(len(list(R('stops.txt'))),sum(T.values()),sorted(d.items())[:3],[x for x in sorted(d.items()) if '20261227'<=x[0]<='20270210'],[(c['start_date'],c['end_date']) for c in R('calendar.txt')][:4])
