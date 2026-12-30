exec(open('tt1.py').read().split("t=open(")[0])
stops={r['stop_id']:(r['stop_name'],) for r in R('stops.txt')}
D=C.defaultdict(set)
for r in R('calendar_dates.txt'): D[r['service_id']].add(r['date'])
T={r['trip_id']:r for r in R('trips.txt')};ids={s for s,v in stops.items() if v[0].startswith('Czeremcha')};print({stops[s][0] for s in ids})
L=C.defaultdict(list)
for r in R('stop_times.txt'): L[r['trip_id']].append((int(r['stop_sequence']),r['stop_id'],r['departure_time']))
O=C.defaultdict(set)
for t,l in L.items():
    if any(x[1] in ids for x in l):
        l.sort();O[(T[t]['route_id'],stops[l[0][1]][0],stops[l[-1][1]][0],l[0][2][:5],T[t]['trip_short_name'],T[t]['plk_train_name'])]|=D[T[t]['service_id']]
for k,d in sorted(O.items()): print(k,len(d),min(d),max(d))
