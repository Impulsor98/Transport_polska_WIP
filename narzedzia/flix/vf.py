# oczekiwane odjazdy 5.01.2027 (wtorek) i 9.01 (sobota) wprost z GTFS, niezależnie od budowy danych
import zipfile,csv,io,json,collections as C
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
z=zipfile.ZipFile('eu.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'));W=ZoneInfo('Europe/Warsaw')
S={r['stop_id']:r['stop_name'] for r in rd('stops.txt')};want={'Kielce, Bus Station':'Kielce, dworzec autobusowy','Lublin, Bus Station Lublin':'Lublin, Dworzec Lublin','Szczecin, Bus Station':'Szczecin, dworzec autobusowy','Rzeszow, Bus Station':'Rzeszów, dworzec autobusowy','Zakopane, Bus station':'Zakopane, dworzec autobusowy','Opole, Bus station':'Opole, dworzec autobusowy','Suwalki, Bus Station':'Suwałki, dworzec autobusowy','Gdansk, Gdansk Airport':'Gdańsk, lotnisko','Klodzko, Kosciuszki (Market) 15 and 16':'Kłodzko, ul. Kościuszki','Warsaw, Bus Station West':'Warszawa, Dworzec Zachodni'}
cal={r['service_id']:r for r in rd('calendar.txt')};ex=C.defaultdict(set)
for r in rd('calendar_dates.txt'):ex[r['service_id']].add(r['date'])
T={r['trip_id']:r['service_id'] for r in rd('trips.txt')};L=C.defaultdict(list)
for r in rd('stop_times.txt'):L[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],r['departure_time']))
D='monday tuesday wednesday thursday friday saturday sunday'.split();o={d:{v:[] for v in want.values()} for d in('2027-01-05','2027-01-09')}
for t,l in L.items():
    l.sort()
    if not any(S[x[1]] in want for x in l[:-1]):continue
    c=cal[T[t]]
    for d in o:
        for k in range(-3,1):
            b=datetime.fromisoformat(d).replace(tzinfo=timezone.utc)+timedelta(k);s=b.strftime('%Y%m%d')
            if not(c['start_date']<=s<=c['end_date'] and c[D[b.weekday()]]=='1' and s not in ex[T[t]]):continue
            for x in l[:-1]:
                if S[x[1]] in want:
                    h,m,_=map(int,x[2].split(':'));u=(b+timedelta(minutes=h*60+m)).astimezone(W)
                    if u.strftime('%Y-%m-%d')==d:o[d][want[S[x[1]]]].append(u.strftime('%H:%M'))
json.dump({d:{k:sorted(v) for k,v in q.items()} for d,q in o.items()},open('exp.json','w'))
