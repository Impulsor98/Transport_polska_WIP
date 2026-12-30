import json,math,re,collections as C,os
A='/home/user/mapa-kolejowa/bus/';js=lambda f:(lambda s:json.loads(s[s.index('{'):s.rindex('}')+1]))(open(f).read())
P=[]
for f in sorted(os.listdir(A)):
    if f.endswith('.js') and not f.endswith('-rj.js') and f!='spis.js': P+=[(f[:-3],s[0],s[1],s[2]) for s in js(A+f)['st']]
T=[('tram',s[0],s[1],s[2]) for s in js('przed/trams.js')['st']]
g=C.defaultdict(list)
for p in P+T: g[int(p[2]//.2),int(p[3]//.2)].append(p)
H=C.Counter();ex=C.defaultdict(list)
W=lambda n:set(re.findall(r'\w+',n.lower()))
for p in P:
    for i in(-1,0,1):
        for j in(-1,0,1):
            for q in g.get((int(p[2]//.2)+i,int(p[3]//.2)+j),()):
                if q[0]!='tram' and q[:4]<=p[:4] or q[0]==p[0]: continue
                d=math.dist(p[2:],q[2:]);b=0 if d<.015 else 1 if d<.03 else 2 if d<.06 else 3 if d<.12 else 4 if d<.2 else 5
                if b==5: continue
                a,c=W(p[1]),W(q[1]);s='nazwa' if a<=c or c<=a else 'wspólne' if len(a&c) else 'inna';H[b,s]+=1;ex[b,s].append((p[0],p[1],q[0],q[1],round(d*1000)))
import random;random.seed(1)
for k in sorted(H): print(k,H[k],random.sample(ex[k],min(5,len(ex[k]))))
