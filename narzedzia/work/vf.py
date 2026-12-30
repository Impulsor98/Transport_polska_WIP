import re,sys,subprocess
exec(open('cz.py').read().split("L=C.defaultdict(list)")[0])
out=open('tm.log').read();legs=set()
for blk in out.split('## ')[1:]:
    d=blk[:10].replace('-','')
    if d>'20270128': continue
    if '(jutro)' in blk or 'jutro' in blk: continue
    for m in re.finditer(r'(?:^|; |\| )(?:[A-ZŁŚ][\w ]{0,10}?) (\d\d:\d\d) ([^;:]+?) (\d\d:\d\d) ([^;|\n:]+?)(?=;|\n|$)',blk): legs.add((d,)+m.groups())
S=C.defaultdict(list)
for r in R('stop_times.txt'): S[r['trip_id']].append((stops[r['stop_id']][0],r['arrival_time'][:5],r['departure_time'][:5]))
ix=C.defaultdict(set)
for t,l in S.items():
    for n,x in enumerate(l): ix[(x[0],x[2])].add((t,n))
ok=bad=0
for d,a,A,b,B in sorted(legs):
    hit=any(d in D[T[t]['service_id']] and any(y[0]==B and y[1]==b for y in S[t][n+1:]) for t,n in ix[(A,a)])
    ok+=hit;bad+=not hit
    if not hit: print('BRAK',d,a,A,b,B)
print('odcinki zgodne z GTFS',ok,'niezgodne',bad)
