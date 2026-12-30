import zipfile,csv,io,collections as C,statistics as st,pickle
z=zipfile.ZipFile('eu.zip');rd=lambda f:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))
S={s['stop_id']:s for s in rd('stops.txt')};T={t['trip_id']:t for t in rd('trips.txt')};L=C.defaultdict(list)
for r in rd('stop_times.txt'): L[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],r['arrival_time'],r['departure_time'],r['pickup_type'],r['drop_off_type']))
m=lambda t:int(t[:-6])*60+int(t[-5:-3]);D=C.defaultdict(list)
for t,l in L.items():
    l.sort()
    for i,a in enumerate(l):
        for b in l[i+1:]:
            x,y=S[a[1]]['stop_name'],S[b[1]]['stop_name']
            for p,q in(('London Victoria','Lille'),('London Victoria','Brussels'),('Vilnius','Warsaw, Bus Station "Warszawa Zach'),('Kaunas','Warsaw, Bus Station "Warszawa Zach')):
                if x.startswith(p) and y.startswith(q):D[p,q,'tam'].append(m(b[2])-m(a[3]))
                if x.startswith(q) and y.startswith(p):D[p,q,'powrót'].append(m(b[2])-m(a[3]))
for k,v in D.items():print(k,len(v),st.median(v),min(v))
cal={c['service_id']:c for c in rd('calendar.txt')};W=C.defaultdict(C.Counter)
for t,l in L.items():
    c=cal[T[t]['service_id']];k=(T[t]['route_id'],l[0][1]);w='zima' if c['end_date']<'20270328' else 'lato' if c['start_date']>='20270328' else None
    if w and S[l[0][1]]['stop_timezone']=='Europe/Warsaw': W[k][w,l[0][3]]+=1
n=0
for k,c in W.items():
    a={x[1] for x in c if x[0]=='zima'};b={x[1] for x in c if x[0]=='lato'}
    if a and b and n<8 and len(a)<4: print(k[0],S[k[1]]['stop_name'][:30],sorted(a),sorted(b));n+=1
print(C.Counter((x[4],x[5]) for l in L.values() for x in l))
h=C.Counter(int(x[3][:2])%24 for l in L.values() for x in l if S[x[1]]['stop_timezone']=='Europe/Warsaw');print('godziny PL',[h[i] for i in range(24)])
pickle.dump((S,T,dict(L),cal),open('d.pkl','wb'))
