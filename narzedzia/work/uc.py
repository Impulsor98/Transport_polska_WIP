import pickle,math,collections as C
pl,S=pickle.load(open('seg.pkl','rb'))
def L(g): return sum(math.hypot((a[0]-b[0])*68,(a[1]-b[1])*111.2) for a,b in zip(g,g[1:]))
for flag in('is_under_construction','is_disused'):
    T=[s for s in S if flag in s['f'] ]
    par={}
    def f(x):
        while par.setdefault(x,x)!=x: x=par[x]
        return x
    for s in T:
        ks=[k for k,_ in s['k']] or [s['src']]
        for k in ks[1:]: par[f(k)]=f(ks[0])
        s['r']=ks[0]
    G=C.defaultdict(list)
    for s in T: G[f(s['r'])].append(s)
    R=sorted(((sum(L(s['g']) for s in v),v) for v in G.values()),key=lambda t:-t[0])
    print('==',flag,len(T),len(R),round(sum(r[0] for r in R)),'>5km:',sum(r[0]>5 for r in R))
    for l,v in R[:45 if flag!='is_disused' else 70]:
        xs=[p[0] for s in v for p in s['g']];ys=[p[1] for s in v for p in s['g']]
        print(round(l,1),len(v),f"x{min(xs):.2f}-{max(xs):.2f} y{min(ys):.2f}-{max(ys):.2f}",{s['n'] for s in v if s['n']},{s['c'] for s in v},end=' ; ' if flag=='is_disused' else '\n')
