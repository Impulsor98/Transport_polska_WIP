# Piotrków Tryb.: GTFS; dni według komunikatu przewoźnika (Sylwester jak w ferie do 20, Nowy Rok jak niedziela 10–20)
import sys,csv,io,zipfile
sys.path.insert(0,'/sciezka/robocza/ptr')
from kursy import *
from datetime import date,timedelta
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];R=[];SY,NR_=date(2026,12,31),date(2027,1,1)
typ=lambda d:'N' if d.weekday()==6 or d==date(2027,1,6) else 'S' if d.weekday()==5 else 'F' if date(2027,1,18)<=d<=date(2027,1,29) else 'W'
CAL=[(typ(d),d) for d in DNI if d not in(SY,NR_)]+[('Y',SY),('Z',NR_)]
for k,q in K.items():
    l=q['s'];t0=l[0][0];R.append((LIN[q['r']],q['d'],l))
    if q['d']=='F' and t0<=1200:R.append((LIN[q['r']],'Y',[x for x in l if not(x[0]>=960 and re.match('Dworzec kolejowy 01|Słowackiego-Sąd 01',ST[x[1]][0]))])) # zamknięta ul. Słowackiego
    if q['d']=='N' and 600<=t0<=1200:R.append((LIN[q['r']],'Z',l))
uz=sorted({s for *_,l in R for _,s in l},key=int)
z=zipfile.ZipFile(D+'../pks/z/piotrkow.zip','w',zipfile.ZIP_DEFLATED)
def zap(f,h,w): b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
T=lambda t:f'{t//60:02}:{t%60:02}:00'
zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1','MZK Piotrków Trybunalski','https://mzk.piotrkow.pl','Europe/Warsaw']])
zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in sorted(set(LIN.values()))])
zap('calendar_dates.txt',['service_id','date','exception_type'],[[a,f'{d:%Y%m%d}',1] for a,d in CAL])
zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[s,ST[s][0],ST[s][2],ST[s][1]] for s in uz])
zap('trips.txt',['route_id','service_id','trip_id'],[[l,d,i] for i,(l,d,_) in enumerate(R)])
zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,T(t),T(t),s,j] for i,(_,_,l) in enumerate(R) for j,(t,s) in enumerate(l)]);z.close();print('zapisane',len(R),len(uz),C.Counter(d for _,d,_ in R))
