# kończy kursy (przystanek końcowy z podglądu kursu) i zapisuje GTFS
import subprocess,time,sys
sys.path.insert(0,'/sciezka/robocza/stg')
from kursy import *
from concurrent.futures import ThreadPoolExecutor
NAZ={}
DOD={'166':(15.06519,53.32992),'178':(14.99343,53.29411),'210':(15.07736,53.28151),'221':(15.01282,53.35605),'68':(15.02117,53.3517),'243':(15.030731,53.368361)} # OSM: położenia, których nie ma na mapie przewoźnika
os.makedirs(D+'kurs',exist_ok=True)
P={(kat,ki,tuple(sorted(q['s'])),k):[k] for (kat,ki,k),q in K.items()} # każdy kurs osobno, z podglądu przewoźnika
def g(x):
    kat,ki,s,z=x;k=min(P[x]);f=f'{D}kurs/{kat}_{ki}_{k}'
    if not os.path.exists(f) or os.path.getsize(f)<500:
        for i in range(3):
            r=subprocess.run(['curl','-s','-m','20','-o',f,'-w','%{http_code}',f'https://rozklady.mpkstargard.pl/kurs.php?kat={kat}&kier={ki}&nr={s[0]}&kurs={k}&a=1'],capture_output=True,text=True);time.sleep(.15)
            if r.stdout=='200':break
            time.sleep(2)
    return x,k,rd(f)
with ThreadPoolExecutor(3) as e:R=list(e.map(g,P))
IDS={}
for f in glob.glob(H+'*.html')+glob.glob(D+'kurs/*'):
    for n,i,t in re.findall(r'kiedyprzyjedzie\.pl/(\d+)"[^>]*>\d+</a></div><a href="przystanek-(\d+)\.html">(.*?)</a>',rd(f),re.S):IDS[i]=n;NAZ[n]=cz(t)
roz=C.Counter();TRIP=[]
for (kat,ki,s,z),k0,h in R:
    v=lambda n:re.search(f'id="{n}" value="([^"]*)"',h)[1].split(';')
    w=[(IDS.get(a,a),int(b[:2])*60+int(b[3:])) for a,b in zip(v('stop_ids'),v('stop_deps'))]
    x=K[kat,ki,k0];l=[];p=0
    for n,t in w:
        if not l and t<180:t+=1440
        while l and t<p:t+=1440
        l.append((n,t));p=t
    c=dict(l) ;zg=sum((SL[kat,ki,i],t) in l for i,t in x['s'].items());roz['zgodne' if zg==len(x['s']) else 'inne słupki']+=1
    assert len(l)>1 and l[-1][1]-l[0][1]<150 and zg>=len(x['s'])*.6,(kat,ki,k0,zg,len(x['s']),l)
    TRIP.append((kat.split('_')[0].lstrip('0'),x['d'],frozenset(x['n']),l))
print('wzory',len(P),'kursy',len(TRIP),dict(roz),'kończy się w',C.Counter(l[-1][0] for *_,l in TRIP).most_common(8))

from datetime import date,timedelta
POZ={n:((x,y) if x<30 else (y,x)) for n,(x,y,_) in POZ.items()}
POZ.update(DOD)
uz=sorted({n for *_,l in TRIP for n,_ in l},key=int);print('bez położenia',[(n,NAZ.get(n)) for n in uz if n not in POZ])
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SW={date(2027,1,1),date(2027,1,6)}
def jedzie(typ,noty,d):
    if d in SW or d.weekday()==6:t='D'
    elif d.weekday()==5:t='S'
    else:t='W'
    szk=d>=date(2027,1,2)
    if not(typ==t or typ=='HD' and t=='D' or t=='W' and typ==('N' if szk else 'F')):return False
    for n in noty:
        if n.startswith('nie kursuje') and (d==date(2026,12,31) and '31 grudnia' in n or d==date(2027,1,1) and '1 stycznia' in n):return False
    return True
SV={}
for i,(l,d,n,_) in enumerate(TRIP):SV.setdefault((d,n),len(SV))
z=zipfile.ZipFile(D+'../pks/z/stargard.zip','w',zipfile.ZIP_DEFLATED)
def zap(f,h,w): b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
T=lambda t:f'{t//60:02}:{t%60:02}:00'
zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1','MPK Stargard','https://rozklady.mpkstargard.pl','Europe/Warsaw']])
zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in sorted({t[0] for t in TRIP})])
zap('calendar_dates.txt',['service_id','date','exception_type'],[[i,f'{x:%Y%m%d}',1] for (d,n),i in SV.items() for x in DNI if jedzie(d,n,x)])
zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[n,NAZ[n],round(POZ[n][1],6),round(POZ[n][0],6)] for n in uz if n in POZ])
zap('trips.txt',['route_id','service_id','trip_id'],[[l,SV[d,n],i] for i,(l,d,n,_) in enumerate(TRIP)])
zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,T(t),T(t),n,j] for i,t4 in enumerate(TRIP) for j,(n,t) in enumerate(t4[3]) if n in POZ]);z.close()
print('zapisane; linie',sorted({t[0] for t in TRIP},key=int),'noty nieobsłużone',{n for t in TRIP for n in t[2] if '31 grudnia' not in n and '1 stycznia' not in n})
