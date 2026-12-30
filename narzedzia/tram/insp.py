import sys,zipfile,csv,io,collections
n=sys.argv[1]
try: z=zipfile.ZipFile(f'z/{n}.zip')
except Exception as e: print(n,'BRAK',e);sys.exit()
rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig')) if f in z.namelist() else []
rt=[r for r in rd('routes.txt')];tr=[r for r in rt if r['route_type'] in('0','900')]
ids={r['route_id'] for r in tr};T=[t for t in rd('trips.txt') if t['route_id'] in ids]
c=collections.defaultdict(list)
d=[(r['start_date'],r['end_date']) for r in rd('calendar.txt')];cd=[r['date'] for r in rd('calendar_dates.txt') if r['exception_type']=='1']
print(n,'typy',dict(collections.Counter(r['route_type'] for r in rt)),'tram',len(tr),sorted({r['route_short_name'] for r in tr},key=lambda s:(len(s),s))[:60],'kursy',len(T),'kal',min([a for a,_ in d] or ['-']),max([b for _,b in d] or ['-']),'dni',min(cd or['-']),max(cd or['-']),'shapes','shapes.txt' in z.namelist())
