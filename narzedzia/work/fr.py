exec(open('tt1.py').read().split("used=C.Counter()")[0])
tr=C.defaultdict(list)
for r in R('stop_times.txt'): tr[r['trip_id']].append((int(r['stop_sequence']),r['stop_id']))
T={r['trip_id']:r for r in R('trips.txt')};RT={r['route_id']:r for r in R('routes.txt')}
F=C.Counter();ex={}
for t,l in tr.items():
    l.sort()
    for e in(l[0][1],l[-1][1]):
        if stops[e][3]: F[e]+=1;ex.setdefault(e,(T[t]['trip_headsign'],T[t]['route_id'],T[t]['shape_id'],[stops[x[1]][0] for x in l][-4:]))
for e,c in F.most_common(): print(c,e,stops[e],ex[e])
