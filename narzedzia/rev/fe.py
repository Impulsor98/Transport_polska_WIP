import zipfile,csv,io,sys,os,collections as C,datetime as D
def R(Z,f):
    try:return csv.DictReader(io.TextIOWrapper(Z.open(f),'utf-8-sig'))
    except KeyError:return []
for k in sys.argv[1:]:
    Z=zipfile.ZipFile('../pks/z/%s.zip'%k);dn=C.defaultdict(set);S=D.date(2026,11,1)
    for r in R(Z,'calendar.txt'):
        a,b=[D.date(int(r[q][:4]),int(r[q][4:6]),int(r[q][6:8])) for q in('start_date','end_date')]
        d=max(a,S)
        while d<=min(b,D.date(2027,2,28)):
            if r[('monday','tuesday','wednesday','thursday','friday','saturday','sunday')[d.weekday()]]=='1':dn[r['service_id']].add(d)
            d+=D.timedelta(1)
    for r in R(Z,'calendar_dates.txt'):
        x=r['date'];d=D.date(int(x[:4]),int(x[4:6]),int(x[6:8]));(dn[r['service_id']].add if r['exception_type']=='1' else dn[r['service_id']].discard)(d)
    n=C.Counter();sh=t0=0
    for t in R(Z,'trips.txt'):
        t0+=1;sh+=bool(t.get('shape_id','').strip())
        for d in dn.get(t['service_id'],()):n[d]+=1
    w=C.defaultdict(list)
    for d,c in sorted(n.items()):w['pwścpsn'[d.weekday()]+('' if d.weekday()!=2 else '')].append(c)
    print(k,min(n),max(n),'shape %d/%d'%(sh,t0),'| so',[n[d] for d in sorted(n) if d.weekday()==5][:6],'nd',[n[d] for d in sorted(n) if d.weekday()==6][:6],'śr',[n[d] for d in sorted(n) if d.weekday()==2][:6],'1.1:',n[D.date(2027,1,1)],'6.1:',n[D.date(2027,1,6)],'|',[r['route_short_name'] for r in R(Z,'routes.txt')][:6],'|',[s['stop_name'] for s in R(Z,'stops.txt')][5:400:70])
