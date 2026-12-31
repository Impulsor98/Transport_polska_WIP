# przystanki w złym miejscu i kursy z niemożliwym skokiem: odległość w linii prostej kontra minuty
import re,sys
src=open('geo.py').read().split('W=[]')[0];exec(src)
NZ=C.defaultdict(lambda:[0,0,set()]);SK=C.Counter();ex={}
for k in keys:
    S=P[k]['st'];g=lambda v:S[v-100000] if v>=100000 else ST[v]
    for r in R[k]['runs']:
        q=r[3]
        for pat in r[4]:
            tm=pat[0];tm=[M36(c) for c in tm] if isinstance(tm,str) else tm
            if len(tm)!=len(q)-1:ex['dl',k]=(len(tm),len(q));continue
            n=len(pat[1])//2
            for i,m in enumerate(tm):
                a,b=g(q[i]),g(q[i+1]);s=d(a[1:3],b[1:3]);v=s/(m+1)*60;bad=v>85 and s>2.2
                for e in(q[i],q[i+1]):NZ[k,e][0]+=n;NZ[k,e][1]+=n*bad
                if bad:SK[k,r[1],a[0],b[0],round(s,1),m]+=n;NZ[k,q[i]][2].add((b[0],round(s,1),m));NZ[k,q[i+1]][2].add((a[0],round(s,1),m))
print(ex);print(len(SK),sum(SK.values()));print(C.Counter(k[0] for k in SK).most_common())
print('PRZYSTANKI');n=0
for (k,e),(a,b,z) in sorted(NZ.items(),key=lambda x:-x[1][1]):
    if b>.45*a and n<70:n+=1;s=(P[k]['st'][e-100000] if e>=100000 else ST[e]);print(k,s[0],s[1:3],f'{b}/{a}',sorted(z)[:4])
print('SKOKI');[print(*k,n) for k,n in SK.most_common(60)]
