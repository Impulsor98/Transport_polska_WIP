exec(open('cz.py').read().split("L=C.defaultdict(list)")[0])
K={s for s,v in stops.items() if v[0] in('Kraków Główny','Zakopane')}
L=C.defaultdict(list)
for r in R('stop_times.txt'):
    if T[r['trip_id']]['route_id'].startswith('KM_'): L[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],r['arrival_time'][:5],r['departure_time'][:5],{k:v for k,v in r.items() if k not in('trip_id','stop_id','stop_sequence','arrival_time','departure_time') and v}))
for t,l in L.items():
    if any(x[1] in K for x in l):
        l.sort();d=sorted(D[T[t]['service_id']]);P=[(stops[x[1]][0],x[2],x[3]) for x in l if stops[x[1]][0] in("Kraków Główny","Zakopane","Warszawa Centralna","Warszawa Zachodnia","Włoszczowa Północ")];print(T[t]["trip_short_name"],T[t]["route_id"],stops[l[0][1]][0],"→",stops[l[-1][1]][0],len(d),d,P)
print([r for r in R('routes.txt') if r['route_id'].startswith('KM_RE1') or r['route_id'].startswith('KM_Z')])
