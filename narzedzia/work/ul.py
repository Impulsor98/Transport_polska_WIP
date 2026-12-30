exec(open('tt1.py').read().split("t=open(")[0])
D=C.defaultdict(set)
for r in R('calendar_dates.txt'): D[r['service_id']].add(r['date'])
T={r['trip_id']:r['service_id'] for r in R('trips.txt')};c=C.Counter()
for r in R('stop_times.txt'):
    if r['stop_id'].startswith('33712'):
        for d in D[T[r['trip_id']]]: c[d]+=1
print(sorted(c.items()))
