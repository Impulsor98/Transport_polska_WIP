import zipfile,csv,io,collections as C
def L(f):
    z=zipfile.ZipFile(f'pks/z/{f}.zip');R=lambda n:csv.DictReader(io.TextIOWrapper(z.open(n),'utf-8-sig'))
    r={x['route_id']:x['route_short_name'] for x in R('routes.txt') if x['route_type']=='3'};t={x['trip_id']:x for x in R('trips.txt') if x['route_id'] in r and x['service_id'].endswith('11580_14')};s=C.defaultdict(list)
    for x in R('stop_times.txt'):
        if x['trip_id'] in t: s[x['trip_id']].append((int(x['stop_sequence']),x['departure_time'][:5],x['stop_id'],x.get('pickup_type'),x.get('drop_off_type')))
    return r,t,{k:sorted(v) for k,v in s.items()}
A=L('lodz_of');B=L('lodz_zbk')
key=lambda D,i:(D[0][D[1][i]['route_id']],D[2][i][0][1],D[2][i][-1][1])
b=C.Counter(key(B,i) for i in B[2]);a=C.Counter(key(A,i) for i in A[2]);print(sum(a.values()),sum(b.values()),sum((a&b).values()))
ex=[i for i in A[2] if key(A,i) not in b];print('nadmiar',len(ex));la=C.Counter(k[0] for k in a.elements());lb=C.Counter(k[0] for k in b.elements());print([(l,la[l],lb[l]) for l in sorted(la) if la[l]!=lb[l]][:60])
for i in ex[:5]: print(A[1][i],len(A[2][i]),A[2][i][0],A[2][i][-1])
i=next(i for i in A[2] if i not in ex);print(A[1][i],A[2][i][0])
nb=[k for k in b if k not in a];print('tylko zbk',len(nb),nb[:8])
