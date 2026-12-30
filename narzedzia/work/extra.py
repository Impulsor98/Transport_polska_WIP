import heapq
from scipy.spatial import cKDTree
_pl,_S=pickle.load(open('seg.pkl','rb'))
def comp(sel,stat,mink,note,pref):
    G=C.defaultdict(list);pt={}
    for s in _S:
        if not sel(s): continue
        g=[xy(*p[:2]) for p in s['g']];cum=[0]
        for a,b in zip(g,g[1:]): cum.append(cum[-1]+dist(a,b))
        prev=None
        for i,p in enumerate(g):
            k=(round(p[0],3),round(p[1],3));pt[k]=p
            if prev is not None and prev!=k: G[prev].append((k,dist(pt[prev],p),s['n']));G[k].append((prev,dist(pt[prev],p),s['n']))
            prev=k
    # sklej przerwy do 250 m między końcówkami
    ks=list(G);T=cKDTree([pt[k] for k in ks])
    ends=[k for k in ks if len(G[k])==1]
    for k in ends:
        for j in T.query_ball_point(pt[k],.25):
            o=ks[j]
            if o!=k: G[k].append((o,dist(pt[k],pt[o])+.05,None))
    # stacje na torach
    st={}
    allst={}
    for v in OS.values():
        for p,z,nm in v: allst[(round(p[0],2),round(p[1],2))]=(nm,p,z)
    for nm,p,z in allst.values():
        d,j=T.query(p)
        if d<.45 and (z!='con'): st.setdefault(ks[j],(nm,p,z,d))
    # czynne stacje przy końcach
    act=[i for i,x in enumerate(nodes) if x['a']];TA=cKDTree([nodes[i]['p'] for i in act])
    for k in ends:
        d,j=TA.query(pt[k])
        if d<2.2 and k not in st: x=nodes[act[j]];st[k]=(x['n'],x['p'],'ok',d)
    can={};canon={}
    for k,(nm,p,z,d) in sorted(st.items(),key=lambda e:e[1][3]):
        for (m,kk) in list(can.items()):
            if m[0]==nn(nm) and dist(st[kk][1],p)<2.5: canon[k]=kk;break
        else: can[(nn(nm),k)]=k;canon[k]=k
    seen=set();E={}
    for k0 in st:
        H=[(0,0,k0,None)];D_={};c=0
        while H:
            d,_,k,nm=heapq.heappop(H)
            if k in D_: continue
            D_[k]=d
            if k!=k0 and k in st:
                a,b=sorted((canon[k0],canon[k]))
                if a==b or canon[k]==canon[k0]: continue
                E.setdefault((a,b),(d,nm));continue
            if d>28: continue
            for o,w,n2 in G[k]:
                if o not in D_: c+=1;heapq.heappush(H,(d+w,c,o,nm or n2))
    # drzewo: odrzuć krawędzie-skróty
    adj=C.defaultdict(set)
    for (a,b),(d,nm) in sorted(E.items(),key=lambda e:e[1][0]):
        if st[a][0]==st[b][0] or dist(st[a][1],st[b][1])<.8: continue
        # pomiń gdy już połączone krótko
        Q=[(0,a)];vis={};ok=True
        while Q:
            x,u=heapq.heappop(Q)
            if u in vis or x>d*1.25+1: continue
            vis[u]=x
            if u==b: ok=False;break
            for v,w in adj[u]: heapq.heappush(Q,(x+w,v))
        if ok: adj[a].add((b,d));adj[b].add((a,d))
    have=set()
    for _,_,_,ids in segs:
        for a,b in zip(ids,ids[1:]): have.add(frozenset((nn(nodes[a]['n']),nn(nodes[b]['n']))))
    # składowe -> łańcuchy
    used=set();cnt=0
    def nb(u): return [v for v,_ in adj[u] if frozenset((u,v)) not in used and frozenset((nn(st[u][0]),nn(st[v][0]))) not in have]
    cs=set();
    for r in list(adj):
        if r in cs: continue
        q=[r];cs.add(r);C_=[r]
        while q:
            u=q.pop()
            for v,_ in adj[u]:
                if v not in cs: cs.add(v);q.append(v);C_.append(v)
        while True:
            S0=[u for u in C_ if nb(u)]
            if not S0: break
            u=min(S0,key=lambda u:(len(nb(u))!=1,len(nb(u))));path=[u]
            while nb(path[-1]):
                u=path[-1];c=nb(u)
                if len(path)>1:
                    p0,p1=st[path[-2]][1],st[u][1]
                    c.sort(key=lambda v:-((p1[0]-p0[0])*(st[v][1][0]-p1[0])+(p1[1]-p0[1])*(st[v][1][1]-p1[1]))/max(.1,dist(p1,st[v][1])))
                v=c[0];used.add(frozenset((u,v)))
                if v in path: break
                path.append(v)
            tot=sum(dist(st[a][1],st[b][1]) for a,b in zip(path,path[1:]))
            if len(path)<2 or tot<mink: continue
            ids=[node(st[x][0],st[x][1]) for x in path]
            for x,i in zip(path,ids):
                if stat=='a': nodes[i]['a']=1
            # pomiń, gdy łańcuch dubluje czynną linię
            if sum(nodes[i]['a'] for i in ids)>max(2,.4*len(ids)) and stat=='u': continue
            cnt+=1;num=f'{pref}{cnt}';names[num]=f"{st[path[0]][0]} - {st[path[-1]][0]}"
            segs.append((num,stat,note,ids));print(num,names[num],len(ids),round(tot))
nar=lambda s:s['c']=='narrow_gauge' or bool(s['n'] and re.search(r'[Ww]ąskotor|Dojazdow|KrKD|KrkD|Kreisbahn|Kolej Powiatowa|Kobylinka',s['n']))
comp(lambda s:'is_disused' in s['f'] and s['c'] in('unknown','standard_gauge') and not nar(s),'u',6,'Linia nieczynna, tor istnieje','N')
comp(lambda s:'is_disused' in s['f'] and nar(s),'u',6,'Wąskotorowa, nieczynna, tor istnieje','WN')
comp(lambda s:s['c']=='narrow_gauge' and not s['f']&{'is_disused','is_abandoned','is_under_construction'},'a',4,'Kolej wąskotorowa, zwykle ruch turystyczny i sezonowy','W')
