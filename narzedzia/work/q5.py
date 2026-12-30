exec(open('holes.py').read().split("nm={s[0]")[0].replace("print(","(lambda *a,**k:0)("))
own=C.defaultdict(set)
for q in SG:
    if q[1] in 'ar':
        for v in q[3]: own[v if v>=0 else -v-1].add(LN[q[0]][0])
for q in SG:
    if q[1]!='u' or LN[q[0]][4]: continue
    v=[x if x>=0 else -x-1 for x in q[3]];l=LN[q[0]][0]
    km=sum(math.dist(ST[a][1:3],ST[b][1:3]) for a,b in zip(v,v[1:]))
    if own[v[0]] and own[v[-1]]: print(l,LN[q[0]][1],'|',ST[v[0]][0],sorted(own[v[0]]),'-',ST[v[-1]][0],sorted(own[v[-1]]),len(v),round(km,1),NT[q[2]][:22])
R=json.load(open('pts.json'));import itertools
by=C.OrderedDict()
for r in R: by.setdefault((r[0],r[1]),[]).append((r[3],r[4],r[5]))
print()
SHOWN={LN[q[0]][0] for q in SG}
for (l,n),p in by.items():
    if l not in SHOWN and any(t in n for t in('WARSZAWA','GRODZISK','PSARY','STARZYNY','KRAKÓW','WROCŁAW','POZNAŃ','GDAŃSK','KATOWICE','ŁÓDŹ')): print(l,n,p[:5])
