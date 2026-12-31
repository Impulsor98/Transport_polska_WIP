# audyt geometrii: objazdy, szpice, proste kreski, niemożliwe prędkości na odcinkach autobusów, tramwajów i FlixBusa
import json,re,math,glob,os,collections as C,pickle
M36=lambda c:'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(c)
A='/home/user/mapa-kolejowa/'
def js(f):s=open(A+f).read();return json.loads(s[s.index('{'):s.rindex('}')+1])
D=js('data.js');T=js('trams.js');ST=[[s[0],s[1],s[2]] for s in D['stations']]+[[s[0],s[1],s[2]] for s in T['st']]
PK=json.loads(re.search(r'self\.PACKS=(\[.*?\]);\n',open(A+'packs.js').read(),re.S)[1]);keys=[p['k'] for p in PK]
P={k:js(f'bus/{k}.js') for k in keys};R={k:js(f'bus/{k}-rj.js') for k in keys};d=math.dist
def geo(name,a,b,q,div):
    x,y=round(a[1]*div),round(a[2]*div);o=[(a[1],a[2])]
    for i in range(0,len(q),2):x+=q[i];y+=q[i+1];o.append((x/div,y/div))
    o.append((b[1],b[2]));return o
def sp(o):
    w=[]
    for i in range(1,len(o)-1):
        a,b,c=o[i-1:i+2];p,q=d(a,b),d(b,c)
        if min(p,q)>.04:
            k=((a[0]-b[0])*(c[0]-b[0])+(a[1]-b[1])*(c[1]-b[1]))/p/q
            if k>.94:w.append((round(min(p,q),2),i))
    return max(w) if w else None
W=[]
def chk(w,a,b,o,t,n):
    s=d(o[0],o[-1]);L=sum(map(d,o,o[1:]));v=L/t*60 if t else None
    e=[]
    if L>.5 and L>2.2*s+.3:e.append('objazd')
    x=sp(o)
    if x:e.append('szpic %.2f'%x[0])
    if len(o)==2 and s>.8:e.append('prosta')
    if v and v>95 or t==0 and L>1.2:e.append('szybko')
    if e:W.append((w,a[0],b[0],round(s,2),round(L,2),t,v and round(v),n,e,o[0]))
for k in keys:
    G=P[k];S=[ST and [x[0],x[1],x[2]] for x in G['st']];g=lambda v:S[v-100000] if v>=100000 else ST[v]
    tm={};cn=C.Counter()
    for r in R[k]['runs']:
        for pat in r[4]:
            for z in pat[:1]:
                if isinstance(z,str):
                    for i,c in enumerate(z):
                        e=frozenset(r[3][i:i+2]);m=M36(c);tm.setdefault(e,[]).append(m);cn[e]+=len(pat[1])//2
    for t in G['tracks']:
        a,b=g(t[0]),g(t[1]);e=frozenset(t[:2]);q=sorted(tm.get(e,[]));chk(k,a,b,geo(k,a,b,t[2:],500),q[len(q)//2] if q else None,cn[e])
for kk,q in T['tracks'].items():
    a,b=map(int,kk.split(','));chk('TRAM',ST[a],ST[b],geo('',ST[a],ST[b],q,500),None,0)
F=js('flix.js');Q=js('flixrj.js');FS=ST[:]+[None]*(F['n']-len(ST))+[[s[0],s[1],s[2]] for s in F['st']]
print(F['n'],len(ST))
for kk,q in Q['tracks'].items():
    a,b=map(int,kk.split(','))
    if FS[a] and FS[b]:chk('FLIX',FS[a],FS[b],geo('',FS[a],FS[b],q,100),None,0)
pickle.dump(W,open('geo.pkl','wb'));print(len(W),C.Counter(x.split()[0] for w in W for x in w[8]))
print(C.Counter((w[0]) for w in W for x in w[8]).most_common(40))
