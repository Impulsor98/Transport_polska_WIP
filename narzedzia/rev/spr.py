# niezależnie od pk.py: kursy w dniu 30.12.2026 (środa) i 9.01.2027 (sobota): linia + godzina ruszenia + godzina końca
import zipfile,csv,io,json,re,sys,collections as C
sys.path.insert(0,'/sciezka/robocza/rev');from pcfg import PK
from datetime import date
sec=lambda x:sum(int(p)*q for p,q in zip(x.split(':'),(60,1,0)))
def raw(f,d,skip):
    z=zipfile.ZipFile(f'../pks/z/{f}.zip');rd=lambda n:csv.DictReader(io.TextIOWrapper(z.open([x for x in z.namelist() if x.endswith(n)][0]),'utf-8-sig')) if any(x.endswith(n) for x in z.namelist()) else iter(())
    fq=sum(1 for _ in rd('frequencies.txt'));wd='monday tuesday wednesday thursday friday saturday sunday'.split()[date(int(d[:4]),int(d[4:6]),int(d[6:])).weekday()]
    S={r['service_id'] for r in rd('calendar.txt') if r[wd]=='1' and r['start_date']<=d<=r['end_date']}
    for r in rd('calendar_dates.txt'):
        if r['date']==d:(S.add if r['exception_type']=='1' else S.discard)(r['service_id'])
    a={x['agency_id']:x['agency_name'] for x in rd('agency.txt') if 'agency_id' in x};R={r['route_id']:r for r in rd('routes.txt') if (r['route_type'] in('3','11','800') or r['route_type'][0]=='7') and not any(a.get(r.get('agency_id'),'').startswith(s) for s in skip)}
    T={t['trip_id'] for t in rd('trips.txt') if t['service_id'] in S and t['route_id'] in R};B={}
    for r in rd('stop_times.txt'):
        if r['trip_id'] in T and r['departure_time'] and not(r.get('pickup_type')=='1'==r.get('drop_off_type')):
            q=float(r['stop_sequence']);b=B.setdefault(r['trip_id'],[q,0,q,0,0]);b[4]+=1
            if q<=b[0]:b[0],b[1]=q,sec(r['departure_time'])
            if q>=b[2]:b[2],b[3]=q,sec(r['arrival_time'])
    return C.Counter((b[1],b[3]) for b in B.values() if b[4]>1),fq
dig={c:i for i,c in enumerate('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')}
for k in sys.argv[1:]:
    s=open(f'/home/user/mapa-kolejowa/bus/{k}-rj.js').read();J=json.loads(s[s.index('{'):s.rindex('}')+1]);o=[]
    for bit,d in((1,'20261230'),(11,'20270109')):
        m=C.Counter()
        for ag,no,n,q,pt in J['runs']:
            for tm,l in pt:
                D=sum(dig[c] for c in tm) if isinstance(tm,str) else sum(tm);t=0
                for i in range(0,len(l),2):
                    t+=l[i]
                    if J['masks'][l[i+1]]>>bit&1:m[t,t+D]+=1
        w=C.Counter();fq=0
        for f in PK[k]['feeds']:
            sp=PK[k].get('span',{}).get(f,(0,31))
            if sp[0]<=bit<sp[1]:c,x=raw(f,d,PK[k].get('skip',[]));w+=c;fq+=x
        o.append(f'{d}: surowe {sum(w.values())}, w mapie {sum(m.values())}, zgodne {sum((w&m).values())}'+(f' FREQ {fq}' if fq else ''))
    print(k,'|',' | '.join(o))
