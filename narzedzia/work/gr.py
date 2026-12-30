import json,math,collections as C
s=open('/home/user/mapa-kolejowa/data.js').read();
import subprocess
d=json.loads(subprocess.run(['node','-e','const fs=require("fs");console.log(JSON.stringify(new Function(fs.readFileSync("/home/user/mapa-kolejowa/data.js","utf8")+";return DATA")()))'],capture_output=True,text=True).stdout)
ST,LN,SG,NT=d['stations'],d['lines'],d['segs'],d['notes']
print(C.Counter((q[1],NT[q[2]][:60]) for q in SG).most_common(40))
def comp(ok):
    p=list(range(len(ST)))
    def f(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    used=set()
    for q in SG:
        if not ok(q):continue
        v=[x if x>=0 else -x-1 for x in q[3]];used|=set(v)
        for a,b in zip(v,v[1:]):p[f(a)]=f(b)
    g=C.defaultdict(list)
    for x in used:g[f(x)].append(x)
    return sorted(g.values(),key=len,reverse=True)
run=lambda q:q[1]=='a' or q[1]=='r' and 'wstrzym' not in NT[q[2]]
for nm,ok in(('kursuje',run),('wszystko',lambda q:1)):
    g=comp(ok);print(nm,len(g),[len(x) for x in g][:40])
    main=set(g[0])
    for x in g[1:45]:
        ls={LN[q[0]][0] or 'W:'+LN[q[0]][1] for q in SG if ok(q) and any((v if v>=0 else -v-1) in x for v in q[3])}
        best=min((math.hypot(ST[a][1]-ST[b][1],ST[a][2]-ST[b][2]),a,b) for a in x for b in main)
        print(len(x),sorted(ls)[:4],ST[best[1]][0],'->',ST[best[2]][0],round(best[0],2))
# końce odcinków w stacji, której nie dzieli inna linia
