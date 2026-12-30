# Przemyśl: kursy z rozkładu MZK (dwa wydania: do 31.12 i od 1.01) → GTFS; dni według komunikatu przewoźnika
import json,glob,csv,io,zipfile,os,collections as C
from datetime import date,timedelta
S='/sciezka/robocza/';D=S+'m3/prz/';DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];NR=date(2027,1,1);SY=date(2026,12,31)
ST={};R=[];SV={};nt=C.Counter();brak=[]
for tt in('1217','1218'):
    if not os.path.exists(f'{D}{tt}_kursy.json'):print('brak wydania',tt);continue
    r=json.load(open(f'{D}{tt}_routes.json'))[0][1];L=dict(zip(r[::2],r[1::2]));K=json.load(open(f'{D}{tt}_kursy.json'));N={}
    for f in glob.glob(f'{D}{tt}_tt*'):
        d=json.load(open(f))
        for day in d[3] if len(d)>3 else []:
            for t in day[4]:N.setdefault(str(t[1]),set()).update(x[0] for x in t[5])
    for k,(l,dn,v) in K.items():
        d=json.load(open(f'{D}{tt}_k{k}.json'));s=d[2][0]
        if len(d[1])!=len(s):brak.append((tt,k,len(d[1]),len(s)));continue
        z=[]
        for (i,t),x in zip(d[1],s):ST[x[0]]=(x[1],x[4],x[3]);z.append((x[0],t))
        assert all(a[1]<=b[1] for a,b in zip(z,z[1:]));no=N.get(k,set())&set('QXY');nt[tuple(no)]+=1
        R.append((L[l],SV.setdefault((tt,tuple(dn),tuple(sorted(no))),len(SV)),z))
def jedzie(k,d):
    tt,dn,no=k
    if (tt=='1217')!=(d<NR):return False
    if d in(NR,date(2027,1,6)) or d.weekday()==6:t='DS'
    elif d.weekday()==5:t='SO'
    else:t='WA' if d<NR or date(2027,1,18)<=d<=date(2027,1,29) else 'RO'
    return t in dn and not(d==SY and 'Q' in no) and not(d==NR and 'X' in no)
z=zipfile.ZipFile(S+'pks/z/przemysl.zip','w',zipfile.ZIP_DEFLATED)
def zap(f,h,w): b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
T=lambda t:f'{t//60:02}:{t%60:02}:00'
zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1','MZK Przemyśl','https://rozklad.mzk.przemysl.pl','Europe/Warsaw']])
zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in sorted({r[0] for r in R})])
zap('calendar_dates.txt',['service_id','date','exception_type'],[[i,f'{d:%Y%m%d}',1] for k,i in SV.items() for d in DNI if jedzie(k,d)])
zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[i,n,a,b] for i,(n,a,b) in ST.items()])
zap('trips.txt',['route_id','service_id','trip_id'],[[l,s,i] for i,(l,s,_) in enumerate(R)])
zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,T(t),T(t),s,j] for i,(_,_,l) in enumerate(R) for j,(s,t) in enumerate(l)]);z.close()
print(len(R),'kursów',len(ST),'słupków',len({r[0] for r in R}),'linii; przypisy',dict(nt),'niezgodne',brak[:5],len(brak),'dni',{k[1] for k in SV})
