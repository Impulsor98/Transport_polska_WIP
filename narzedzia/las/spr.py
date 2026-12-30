import pickle,collections as C,math,numpy as np
from shapely import wkb
KX=111.32*math.cos(math.radians(52));A=lambda g:g.area*KX*111.32
P=pickle.load(open('park.pkl','rb'));np_=[(n,s,c,round(A(wkb.loads(w))),wkb.loads(w).geom_type,{k:v for k,v in t.items() if k in('boundary','protect_class','leisure','protection_title')}) for s,c,n,w,t in P if n and ('Park Narodowy' in n or c=='national_park')]
for r in sorted(np_,key=lambda r:-r[3])[:45]: print(r)
pk=[(round(A(wkb.loads(w)),3),n) for s,c,n,w,t in P if c=='park'];print(len(pk),sum(a>.01 for a,_ in pk),sorted(pk,key=lambda t:-t[0])[:25])
print(sorted([(round(A(wkb.loads(w)),2),n) for s,c,n,w,t in P if c=='garden' and n],key=lambda t:-t[0])[:15])
N=C.Counter()
for i in range(4):
    for s,c,n,w,_ in pickle.load(open(f'las{i}.pkl','rb')):
        if n: N[n]+=A(wkb.loads(w))
print([(n,round(a)) for n,a in N.most_common(60)],len(N))
