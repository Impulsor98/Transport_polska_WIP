import pickle,collections as C
from datetime import date,timedelta
S,T,L,cal=pickle.load(open('d.pkl','rb'));runs,pl,P,bd=pickle.load(open('r.pkl','rb'));used={i for r in runs for i in r[1]}
import zipfile,csv,io
ex=C.defaultdict(set);z=zipfile.ZipFile('eu.zip')
for r in csv.DictReader(io.TextIOWrapper(z.open('calendar_dates.txt'),'utf-8-sig')):ex[r['service_id']].add(r['date'])
W='monday tuesday wednesday thursday friday saturday sunday'.split();D=lambda s:date(int(s[:4]),int(s[4:6]),int(s[6:]));days=C.defaultdict(set)
for t,l in L.items():
    q=[x[1] for x in l if x[1] in pl]
    if not q:continue
    c=cal[T[t]['service_id']];a,b=D(c['start_date']),D(c['end_date'])
    while a<=b:
        if c[W[a.weekday()]]=='1' and a.strftime('%Y%m%d') not in ex[T[t]['service_id']]:
            for i in q:days[i].add(a)
        a+=timedelta(1)
o=sorted((min(days[i]),max(days[i]),len(days[i]),S[i]['stop_name']) for i in pl if i not in used and days[i])
print(len(pl),len(used&pl),len(o),'bez żadnego kursu',[S[i]['stop_name'] for i in pl if not days[i]])
for x in o:print(*x)
for i in pl:
    if S[i]['stop_name'].startswith(('Gizycko','Wilkasy','Mikolajki','Ryn,','Wegorzewo')):
        m=C.Counter(d.strftime('%Y-%m') for d in days[i]);print(S[i]['stop_name'],dict(sorted(m.items())))
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
wz=ZoneInfo('Europe/Warsaw');rn={r['route_id']:r['route_short_name'].replace('FlixBus','').strip() for r in csv.DictReader(io.TextIOWrapper(z.open('routes.txt'),'utf-8-sig'))}
sea={i for i in pl if i not in used};K=C.defaultdict(lambda:C.defaultdict(set))
for t,l in L.items():
    if not any(x[1] in sea for x in l):continue
    sv=T[t]['service_id'];c=cal[sv];a,b=D(c['start_date']),D(c['end_date'])
    while a<=b:
        if c[W[a.weekday()]]=='1' and a.strftime('%Y%m%d') not in ex[sv]:
            for x in l[:-1]:
                if x[1] in sea:
                    u=(datetime(a.year,a.month,a.day,tzinfo=timezone.utc)+timedelta(minutes=int(x[3][:-6])*60+int(x[3][-5:-3]))).astimezone(wz);K[x[1]][rn[T[t]['route_id']],l[-1][1],u.strftime('%H:%M')].add(u.date().isoformat())
            if l[-1][1] in sea:K[l[-1][1]]
        a+=timedelta(1)
pickle.dump({i:(min(days[i]).isoformat(),[(k,min(v),len(v)) for k,v in K[i].items()]) for i in sea},open('sea.pkl','wb'))
