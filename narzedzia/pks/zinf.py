import zipfile,csv,io,glob,collections as C
for f in sorted(glob.glob('z/*.zip')):
    try:
        z=zipfile.ZipFile(f);N=z.namelist();rd=lambda n:list(csv.DictReader(io.TextIOWrapper(z.open(n),'utf-8-sig'))) if n in N else []
        a=rd('agency.txt');r=rd('routes.txt');s=rd('stops.txt');c=rd('calendar.txt');d=rd('calendar_dates.txt')
        la=[float(x['stop_lat']) for x in s if x['stop_lat']];lo=[float(x['stop_lon']) for x in s if x['stop_lon']]
        ds=[x['start_date'] for x in c]+[x['date'] for x in d];de=[x['end_date'] for x in c]+[x['date'] for x in d]
        print(f[2:-4],'|',', '.join(x['agency_name'][:28] for x in a[:3]),len(a),'| linii',len(r),dict(C.Counter(x['route_type'] for x in r)),'przyst',len(s),'%.2f,%.2f'%(sorted(la)[len(la)//2],sorted(lo)[len(lo)//2]),min(ds),max(de),'shapes' if 'shapes.txt' in N else '-')
    except Exception as e:print(f,'!!',repr(e)[:90])
