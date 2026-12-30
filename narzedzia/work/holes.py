import re,heapq
exec(open('gr.py').read().split("print(C.Counter")[0])
TR=d['tracks'];run=lambda q:q[1]=='a' or q[1]=='r' and not any(t in NT[q[2]] for t in('wstrzym','Remont','Bez','Odbud'))
adj=C.defaultdict(dict);pts={}
for q in SG:
    if not run(q): continue
    v=[x if x>=0 else -x-1 for x in q[3]]
    for a,b in zip(v,v[1:]):
        k=(min(a,b),max(a,b));p=[tuple(ST[k[0]][1:3])];x,y=round(p[0][0]*100),round(p[0][1]*100);t=TR.get(f'{k[0]},{k[1]}',[])
        for i in range(0,len(t),2): x+=t[i];y+=t[i+1];p.append((x/100,y/100))
        p.append(tuple(ST[k[1]][1:3]));pts[k]=p;adj[a][b]=adj[b][a]=sum(math.dist(s,e) for s,e in zip(p,p[1:]))
def route(a,lim=1e9):
    D={a:0};H=[(0,a)]
    while H:
        c,v=heapq.heappop(H)
        if c>D[v]: continue
        for o,w in adj[v].items():
            if c+w<D.get(o,lim): D[o]=c+w;heapq.heappush(H,(c+w,o))
    return D
nm={s[0]:i for i,s in reversed(list(enumerate(ST)))}
for a,b,e in[('Warszawa Centralna','Kraków Główny',293),('Warszawa Centralna','Gdańsk Główny',328),('Warszawa Centralna','Poznań Główny',303),('Warszawa Centralna','Wrocław Główny',360),('Kraków Główny','Zakopane',147),('Gdynia Główna','Hel',77),('Warszawa Centralna','Białystok',181),('Wrocław Główny','Jelenia Góra',127),('Szczecin Główny','Świnoujście',117),('Kraków Główny','Rzeszów Główny',158),('Lublin Główny','Warszawa Centralna',175),('Kłodzko Miasto','Kudowa-Zdrój',44),('Katowice','Kraków Główny',78),('Olsztyn Główny','Ełk',160)]:
    print(a,b,round(route(nm[a]).get(nm[b],-1)),'tabl.',e,end=' | ')
print()
# dziury: stacja blisko cudzego toru, ale daleko po sieci
seen=set();out=[]
for a in adj:
    if len(adj[a])!=1: continue
    x,y=ST[a][1:3];o0=next(iter(adj[a]))
    best=None
    for (u,v),p in pts.items():
        if a in(u,v): continue
        if min(abs(p[0][0]-x),abs(p[-1][0]-x))>25 or min(abs(p[0][1]-y),abs(p[-1][1]-y))>25: continue
        m=min(math.dist((x,y),q) for q in p)
        if best is None or m<best[0]: best=(m,u,v)
    if best and best[0]<3:
        D=route(a,60);g=min(D.get(best[1],60),D.get(best[2],60))
        if g>best[0]*3+3+min(math.dist((x,y),ST[t][1:3]) for t in best[1:])*1.5: out.append((ST[a][0],round(best[0],2),ST[best[1]][0],ST[best[2]][0],round(g)))
print(len(out));[print(o) for o in out]
