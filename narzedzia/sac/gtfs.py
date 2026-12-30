# Nowy Sącz: przebiegi kursów z serwisu MPK → GTFS. Od 1.01.2027 według komunikatu: linie 19, 33, 39, 49 znikają,
# a 34, 42 i 46 mają nowy rozkład, którego przewoźnik jeszcze nie pokazuje, więc od tego dnia ich nie ma na mapie.
import json,glob,csv,io,zipfile,sys,collections as C
from datetime import date,timedelta
S='/sciezka/robocza/';DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];NR=date(2027,1,1)
KON={'19','33','39','49','34','42','46'};ST={};R=[];SV={}
for f in sorted(glob.glob(S+'m3/ns/*.json')):
    d=json.load(open(f))
    for v in d['variants']:
        for r in v['runs']:
            s=sorted((x for x in r['stops'] if 'stop_order' in x),key=lambda x:x['stop_order']);t=r['start_time'];l=[]
            for x in s:
                t+=x['stop_time']/60
                if x['name'].startswith('granica '):continue # granice stref, nie przystanki
                ST[x['id']]=(x['name'],float(x['latitude']),float(x['longitude']),x['number']);l.append((x['id'],round(t)))
            assert abs(t-r['start_time']-r['total_time'])<=1,(d['name'],r['name'])
            dn=[r['is_'+q] for q in('monday','tuesday','wednesday','thursday','friday','saturday','sunday')]
            if d['name']=='3' and r['name'] in('3/R/66','3/R/67'):dn=[0,0,0,0,1,0,0] # przypis: kursuje tylko w piątek
            k=(tuple(dn),d['name'] in KON);R.append((d['name'],SV.setdefault(k,len(SV)),l))
def jedzie(k,d):
    dn,kon=k
    if kon and d>=NR:return False
    return dn[6 if d in(NR,date(2027,1,6)) else d.weekday()]
z=zipfile.ZipFile(S+'pks/z/nowysacz.zip','w',zipfile.ZIP_DEFLATED)
def zap(f,h,w): b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
T=lambda t:f'{t//60:02}:{t%60:02}:00'
zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1','MPK Nowy Sącz','https://www.mpk.nowysacz.pl','Europe/Warsaw']])
zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in sorted({r[0] for r in R},key=int)])
zap('calendar_dates.txt',['service_id','date','exception_type'],[[i,f'{d:%Y%m%d}',1] for k,i in SV.items() for d in DNI if jedzie(k,d)])
zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[i,n,a,b] for i,(n,a,b,_) in ST.items()])
zap('trips.txt',['route_id','service_id','trip_id'],[[l,s,i] for i,(l,s,_) in enumerate(R)])
zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,T(t),T(t),s,j] for i,(_,_,l) in enumerate(R) for j,(s,t) in enumerate(l)]);z.close()
print(len(R),'kursów',len(ST),'słupków','linie',len({r[0] for r in R}),'poza zakresem',[(n,a,b) for n,a,b,_ in ST.values() if not(49.45<a<49.75 and 20.5<b<20.95)]);print(sorted({x[0] for x in ST.values()}))
