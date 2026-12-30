import zipfile,csv,io,collections
for n in('pt','wkd','skm'):
    try: z=zipfile.ZipFile(f'in/{n}.zip')
    except Exception as e: print(n,e);continue
    print('==',n,[(i.filename,i.file_size) for i in z.infolist()])
    R=lambda f:list(csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))) if f in z.namelist() else []
    for f in('feed_info.txt','attributions.txt'): print(f,R(f)[:4])
    print([a['agency_name'] for a in R('agency.txt')]);d=sorted({x['date'] for x in R('calendar_dates.txt')});print('daty',d[:1],d[-1:],len(d),[(c['start_date'],c['end_date']) for c in R('calendar.txt')][:3])
    print('stops',len(R('stops.txt')),'routes',len(R('routes.txt')),'trips',len(R('trips.txt')),R('trips.txt')[:1],R('routes.txt')[:1])
