# pary pociągów PKP o tej samej nazwie, które spotykają się na końcu/początku jednego z nich
import zipfile,csv,io,collections as C
Z=zipfile.ZipFile('gtfs/new/pt.zip');R=lambda f:csv.DictReader(io.TextIOWrapper(Z.open(f),'utf-8-sig'))
st={x['stop_id']:x['stop_name'] for x in R('stops.txt')};t={x['trip_id']:x for x in R('trips.txt') if x['plk_train_name']}
S=C.defaultdict(list)
for r in R('stop_times.txt'):
    if r['trip_id'] in t:
        m=lambda q:int(q[:2])*60+int(q[3:5]);S[r['trip_id']].append((int(r['stop_sequence']),m(r['arrival_time']),m(r['departure_time']),st[r['stop_id']]))
D=C.defaultdict(set)
for r in R('calendar_dates.txt'):
    if r['exception_type']=='1':D[r['service_id']].add(r['date'])
N=C.defaultdict(list)
for i,x in t.items():N[x['plk_train_name']].append((x['trip_short_name'],sorted(S[i]),D[x['service_id']]))
o=C.Counter()
for n,l in N.items():
    for a in l:
        for b in l:
            if a[0]==b[0] or not a[2]&b[2]:continue
            e=a[1][-1]
            for q in b[1][:-1]:
                if q[3]==e[3] and 0<=q[2]-e[1]<=60:o[(a[0],b[0],e[3],'dołącza' if q is not b[1][0] else 'przejście',e[1]%1440,q[1]%1440,q[2]%1440)]+=len(a[2]&b[2])
            s=a[1][0]
            for q in b[1][1:]:
                if q[3]==s[3] and 0<=s[2]-q[1]<=60 and q is not b[1][-1]:o[(b[0],a[0],s[3],'odłącza',q[1]%1440,q[2]%1440,s[2]%1440)]+=len(a[2]&b[2])
for k,v in sorted(o.items()):print(*k,v)
