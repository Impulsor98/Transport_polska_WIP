import zipfile,csv,io,collections,re,json
z=zipfile.ZipFile('in/pt.zip')
R=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))
S={r['stop_id']:r for r in R('stops.txt')};print(list(S.values())[:3])
print(list(R('transfers.txt'))[:3],collections.Counter(r['transfer_type'] for r in R('transfers.txt')))
RT={r['route_id']:r for r in R('routes.txt')};print(collections.Counter(r['route_type'] for r in RT.values()));print([(r['agency_id'],r['route_short_name'],r['route_long_name']) for r in RT.values()][::12])
T={r['trip_id']:r for r in R('trips.txt')};print([t for i,t in enumerate(T.values()) if i%7000==0])
D=collections.defaultdict(set)
for r in R('calendar_dates.txt'): D[r['service_id']].add(r['date'])
st=collections.defaultdict(list);n=0
for r in R('stop_times.txt'):
    if n<2: print(r)
    n+=1;st[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],r['arrival_time'],r['departure_time']))
print('st',n)
sec=lambda t:sum(int(a)*b for a,b in zip(t.split(':'),(3600,60,1)))
pat=collections.Counter();seq=set();pair=set()
for t,l in st.items():
    l.sort();b=sec(l[0][3]);pat[tuple((s,sec(a)-b,sec(d)-b) for _,s,a,d in l)]+=1;seq.add(tuple(x[1] for x in l));pair|={(l[i][1],l[i+1][1]) for i in range(len(l)-1)}
print('wzorce',len(pat),'stop/wz',sum(map(len,pat)),'sekw',len(seq),sum(map(len,seq)),'pary',len(pair))
days=collections.Counter()
for t in T.values():
    for d in D[t['service_id']]: days[d]+=1
print(sorted(days.items())[::10])
M=json.load(open('../work/net.json'))['nodes'] if 0 else None
print('sek niezerowe',sum(1 for l in list(st.values())[:5000] for x in l if x[2][-2:]!='00'))
