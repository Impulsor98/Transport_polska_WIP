import zipfile,csv,io,sys,os,collections as C
def R(Z,f):
    try:return csv.DictReader(io.TextIOWrapper(Z.open(f),'utf-8-sig'))
    except KeyError:return []
import datetime as D
for z in sys.argv[1:]:
    try:
        Z=zipfile.ZipFile(z);dn=C.defaultdict(set)
        for r in R(Z,'calendar.txt'):
            a,b=[D.date(int(r[k][:4]),int(r[k][4:6]),int(r[k][6:8])) for k in('start_date','end_date')]
            d=max(a,D.date(2026,12,28))
            while d<=min(b,D.date(2027,1,28)):
                if r[('monday','tuesday','wednesday','thursday','friday','saturday','sunday')[d.weekday()]]=='1':dn[r['service_id']].add(d.strftime('%Y%m%d'))
                d+=D.timedelta(1)
        for r in R(Z,'calendar_dates.txt'):
            if '20261228'<=r['date']<='20270128':(dn[r['service_id']].add if r['exception_type']=='1' else dn[r['service_id']].discard)(r['date'])
        n=C.Counter();rt=set()
        for t in R(Z,'trips.txt'):
            for d in dn.get(t['service_id'],()):n[d]+=1
            if dn.get(t['service_id']):rt.add(t['route_id'])
        s=[(float(x['stop_lat']),float(x['stop_lon'])) for x in R(Z,'stops.txt') if x.get('stop_lat','').strip()]
        ag=[a['agency_name'] for a in R(Z,'agency.txt')]
        print(os.path.basename(z)[:-4],'| linii',len(rt),'przyst',len(s),'| śr 30.12:',n['20261230'],'sob 9.1:',n['20270109'],'śr 13.1:',n['20270113'],'śr 27.1:',n['20270127'],'| %.2f %.2f'%(sum(x[0] for x in s)/len(s),sum(x[1] for x in s)/len(s)),ag[:4])
    except Exception as e:print(z,'BŁĄD',repr(e)[:90])
