import zipfile,csv,io,sys,glob,collections as C
for z in sys.argv[1:]:
    try:Z=zipfile.ZipFile(z);tr=list(csv.DictReader(io.TextIOWrapper(Z.open('trips.txt'),'utf-8-sig')))
    except Exception as e:continue
    t=[x for x in tr if 'podhalanin' in ' '.join(str(v) for v in x.values()).lower()]
    if not t:continue
    print('==',z,len(t),list(t[0]))
    ids={x['trip_id'] for x in t};st={x['stop_id']:x['stop_name'] for x in csv.DictReader(io.TextIOWrapper(Z.open('stops.txt'),'utf-8-sig'))}
    S=C.defaultdict(list)
    for r in csv.DictReader(io.TextIOWrapper(Z.open('stop_times.txt'),'utf-8-sig')):
        if r['trip_id'] in ids:S[r['trip_id']].append((int(r['stop_sequence']),r['arrival_time'][:5],r['departure_time'][:5],st[r['stop_id']]))
    D=C.defaultdict(set)
    if 'calendar_dates.txt' in Z.namelist():
        for r in csv.DictReader(io.TextIOWrapper(Z.open('calendar_dates.txt'),'utf-8-sig')):
            if r['exception_type']=='1':D[r['service_id']].add(r['date'])
    G=C.defaultdict(set)
    for x in t:
        s=sorted(S[x['trip_id']]);k=(x.get('trip_short_name'),x.get('block_id'),s[0][2],s[0][3],s[-1][1],s[-1][3],len(s),tuple(q for q in s if q[3].startswith(('Kutno','Łódź'))));G[k]|=D[x['service_id']]
    for k,d in sorted(G.items(),key=str):print(k,len(d),min(d or['-']),max(d or['-']))
