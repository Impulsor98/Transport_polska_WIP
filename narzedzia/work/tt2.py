# każdy przejazd między postojami -> droga po krawędziach mapy, prowadzona kształtem trasy z rozkładu
exec(open('tt1.py').read().split("used=C.Counter()")[0])
import numpy as np,heapq
from scipy.spatial import cKDTree
from multiprocessing import Pool
M,bad,stops=pickle.load(open('tt1.pkl','rb'))
byname={s[0]:i for i,s in enumerate(ST) if s[0]}
NEW=[('Bielawa Centralna','178290','318'),('Słubice','233169','3')]
LOF={}
for n,sid,l in NEW:
    if n not in byname: byname[n]=len(ST);LOF[len(ST)]=l;ST.append([n,round(stops[sid][1],3),round(stops[sid][2],3),1])
AL={'Gdynia Wzgórze Świętego Maksymiliana':'Gdynia Wzgórze Św.Maksymiliana','Sobów':'Tarnobrzeg Sobów','Słubice':'Słubice','Bielawa Centralna':'Bielawa Centralna'}
for c,n,s,cc,nm,d,f in bad:
    if n in AL:
        if AL[n] in byname: M[s]=byname[AL[n]]
    elif d<.7 and cc in('','PL'): M[s]=byname[nm]
K=DATA['tracks'];adj=C.defaultdict(dict);geo={};stat=C.defaultdict(set)
for l,s,n,ids in DATA['segs']:
    p=[i if i>=0 else -i-1 for i in ids]
    for a,b in zip(p,p[1:]):
        k=(min(a,b),max(a,b));stat[k].add(s)
        if k in geo: continue
        g=[(ST[k[0]][1],ST[k[0]][2])]
        q=K.get(f'{k[0]},{k[1]}')
        if q:
            x=round(g[0][0]*100);y=round(g[0][1]*100)
            x,y=g[0]
            for i in range(0,len(q),2): x+=q[i]/100;y+=q[i+1]/100;g.append((x,y))
        g.append((ST[k[1]][1],ST[k[1]][2]));geo[k]=g
E_=list(geo);ei={k:i for i,k in enumerate(E_)};L=[];pts=[];own=[]
for i,k in enumerate(E_):
    g=geo[k];ln=0
    for a,b in zip(g,g[1:]):
        d=math.hypot(a[0]-b[0],a[1]-b[1]);ln+=d
        for j in range(max(1,int(d/.4))): t=(j+.5)/max(1,int(d/.4));pts.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t));own.append(i)
    L.append(ln);adj[k[0]][k[1]]=i;adj[k[1]][k[0]]=i
L=np.array(L);pts=np.array(pts);own=np.array(own);cnt=np.maximum(1,np.bincount(own,minlength=len(L)))
def dij(a,b,W,cap):
    h=[(0,a)];D={a:0};P={}
    while h:
        d,v=heapq.heappop(h)
        if v==b:
            r=[v]
            while r[-1]!=a: r.append(P[r[-1]])
            return r[::-1]
        if d>D[v] or d>cap: continue
        for u,e in adj[v].items():
            n=d+W[e]
            if n<D.get(u,1e9): D[u]=n;P[u]=v;heapq.heappush(h,(n,u))

def job(a):
    seq,sh=a
    if sh is None:
        W=L.tolist();out=[]
        for a,b in zip(seq,seq[1:]):
            ai=math.hypot(ST[a][1]-ST[b][1],ST[a][2]-ST[b][2]);p=dij(a,b,W,ai*1.7+3);out.append(p or [a,b])
        return out,[]
    d,ii=cKDTree(sh).query(pts,distance_upper_bound=3);W=(L*(1+np.bincount(own,weights=np.minimum(d,3)>.35,minlength=len(L))/cnt*4)).tolist();out=[];need=[]
    cs=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(sh,axis=0).T))])
    SP=np.array([(s[1],s[2]) for s in ST]);nd,ni=cKDTree(sh).query(SP,distance_upper_bound=.25)
    pos=0;ix=[]
    for v in seq:  # położenie kolejnych postojów wzdłuż kształtu
        q=np.hypot(*(sh[pos:]-SP[v]).T);m=q.min();c=int(np.argmax(q<m+.15));c=c+int(np.argmin(q[c:c+12]));pos+=c;ix.append(pos)
    for n,(a,b) in enumerate(zip(seq,seq[1:])):
        p=dij(a,b,W,2500);i0,i1=ix[n],ix[n+1];Ls=cs[i1]-cs[i0]
        ln=1e9 if p is None else sum(L[adj[u][v]] for u,v in zip(p,p[1:]))
        off=1 if p is None else 0
        if ln>1.12*Ls+1.2 and Ls>.3:
            near=[(i0,a)]+sorted((int(ni[v]),v) for v in range(len(ST)) if nd[v]<.25 and i0<ni[v]<i1 and v not in(a,b) and (v in RS or not ST[v][0]))+[(i1,b)]
            ok=lambda u,v,ds:(lambda r:r is not None and sum(L[adj[x][y]] for x,y in zip(r,r[1:]))<=1.15*ds+1)(dij(u,v,LL,1.15*ds+1.5))
            pi=0
            for k in range(1,len(near)):
                if ok(a,near[k][1],cs[near[k][0]]-cs[i0]): pi=k
            qi=len(near)-1
            for k in range(len(near)-1,pi,-1):
                if k==len(near)-1 or ok(near[k][1],b,cs[i1]-cs[near[k][0]]): qi=k
            u,v=near[pi],near[qi]
            if qi>pi and u[1]!=v[1]: need.append((u[1],v[1],sh[u[0]:v[0]+1].tolist(),n))
        out.append(p or [a,b])
    return out,need
LL=L.tolist();RS={v for k,v in M.items() if k[0]!='W'}
if __name__=='__main__':
    global_pre={'':z,'W':w};trips=C.defaultdict(list);T={}
    RTE={}
    for pre,zz in global_pre.items():
        for r in R('routes.txt',zz): RTE[pre+r['route_id']]=(r.get('agency_id') if not pre else 'WKD',r['route_short_name'],r['route_long_name'],r['route_type']=='3')
        for r in R('trips.txt',zz): T[pre+r['trip_id']]=dict(r,route_id=pre+r['route_id'],service_id=pre+r['service_id'],pre=pre)
        for r in R('stop_times.txt',zz): trips[pre+r['trip_id']].append((int(r['stop_sequence']),PAR[pre+r['stop_id']],r['arrival_time'],r['departure_time']))
    shp=C.defaultdict(list)
    for r in R('shapes.txt'): shp[r['shape_id']].append((int(r['shape_pt_sequence']),float(r['shape_pt_lon']),float(r['shape_pt_lat'])))
    sec=lambda t:sum(int(a)*b for a,b in zip(t.split(':'),(60,1,1/60)))
    # zagraniczne stacje końcowe: jedna kropka na miasto
    PLN={'Praha hlavní nádraží':('Praha','Praga'),'Praha-Zahradní Město':('Praha','Praga'),'Berlin Gesundbrunnen':('Berlin',''),'Berlin Hauptbahnhof':('Berlin',''),'Berlin-Charlottenburg':('Berlin',''),'Berlin Ostkreuz':('Berlin',''),'Berlin-Lichtenberg':('Berlin',''),'Vilnius':('Wilno','Vilnius'),'Dresden Hauptbahnhof':('Dresden','Drezno'),'Wien Westbahnhof':('Wien','Wiedeń'),'Wien Hauptbahnhof':('Wien','Wiedeń'),'München Hauptbahnhof':('München','Monachium'),'Київ-Пасажирськи':('Kijów','Київ'),'Budapest-Nyugati':('Budapest','Budapeszt'),'Budapest-Keleti':('Budapest','Budapeszt'),'Graz Hauptbahnhof':('Graz',''),'Харків-Пасажирський':('Charków','Харків'),'Leipzig Hauptbahnhof':('Leipzig','Lipsk'),'Кременчук':('Krzemieńczuk','Кременчук'),'Запоріжжя-1':('Zaporoże','Запоріжжя'),'Дніпро-Головний':('Dniepr','Дніпро'),'Рава-Руська':('Rawa Ruska','Рава-Руська'),'Кривий Ріг':('Krzywy Róg','Кривий Ріг'),'Львів-Головний':('Lwów','Львів'),'Одеса-Головна':('Odessa','Одеса'),'Cottbus Hauptbahnhof':('Cottbus','Chociebuż'),'Liberec':('Liberec',''),'Görlitz':('Görlitz',''),'Český Těšín':('Český Těšín','Czeski Cieszyn'),'Trutnov hlavní nádraží':('Trutnov',''),'Schwerin Hauptbahnhof':('Schwerin','')}
    FI={};ALIAS={};FE={};unk=C.Counter();brd=[i for i,s in enumerate(ST) if s[3]&2]
    nf=lambda s:PLN.get(stops[s][0],(stops[s][0],''))
    PT=cKDTree([(x[1],x[2]) for x in ST if x[0]]);near25=lambda s:PT.query(stops[s][1:3])[0]<25
    seqs={};info={}
    for t,l in trips.items():
        l.sort();q=[];pol=[n for n,x in enumerate(l) if x[1] in M]
        bdr={n for n in((pol[0]-1,pol[-1]+1) if pol else ()) if 0<=n<len(l) and stops[l[n][1]][3] not in('','PL') and near25(l[n][1])}
        for n,(_,s,a,d) in enumerate(l):
            v=M.get(s)
            if v is None:
                if stops[s][3] in('','PL'): unk[stops[s][0]]+=1
                elif n in(0,len(l)-1) or n in bdr: q.append((('F',s),sec(a),sec(d)))
                continue
            if q and q[-1][0]==v: q[-1]=(v,q[-1][1],sec(d));continue
            q.append((v,sec(a),sec(d)))
        if sum(not isinstance(x[0],tuple) for x in q)<(1 if any(isinstance(x[0],tuple) for x in q) else 2): continue
        info[t]=q
    # pozycje zagranicznych: kierunek prawdziwy, dalekie przyciągnięte bliżej granicy
    for t,q in info.items():
        pl=[x[0] for x in q if not isinstance(x[0],tuple)];h=next(n for n,x in enumerate(q) if not isinstance(x[0],tuple))
        for m,x in enumerate(q):
            if isinstance(x[0],tuple):
                n,al=nf(x[0][1])
                if n not in FI: FI[n]=dict(s=x[0][1],al=al,nb=C.Counter())
                FI[n]['nb'][pl[0] if m<h else pl[-1]]+=1
    for n,f in FI.items():
        g=min(f['nb'],key=lambda g:math.hypot(ST[g][1]-stops[f['s']][1],ST[g][2]-stops[f['s']][2]));B0=min(brd+[g],key=lambda i:math.hypot(ST[i][1]-stops[f['s']][1],ST[i][2]-stops[f['s']][2])+.3*math.hypot(ST[i][1]-ST[g][1],ST[i][2]-ST[g][2]))
        x,y=stops[f['s']][1:3];gx,gy=ST[g][1:3];d=math.hypot(x-gx,y-gy);m=min(d,105)+max(0,d-160)*.05
        f['id']=len(ST);ST.append([n,round(gx+(x-gx)*m/d,3),round(gy+(y-gy)*m/d,3),33]);ALIAS[f['id']]=f['al']
    print('zagranica',[(n,ST[f['id']][1:3],[(ST[g][0],c) for g,c in f['nb'].most_common()]) for n,f in FI.items()]);print('nieznane',unk)
    for t,q in list(info.items()):
        q=[((FI[nf(x[0][1])[0]]['id'],x[1],x[2]) if nf(x[0][1])[0] in FI else None) if isinstance(x[0],tuple) else x for x in q];q=[x for i,x in enumerate(q) if x and (not i or not q[i-1] or q[i-1][0]!=x[0])]
        if len(q)<2: del info[t];continue
        info[t]=q
        for a in range(len(q)):
            b=a-1 if a else 1
            if ST[q[a][0]][3]&32: FE.setdefault((q[b][0],q[a][0]),(stops[FI[ST[q[a][0]][0]]['s']]))
    key={}
    for t,q in info.items():
        k=tuple(x[0] for x in q if not ST[x[0]][3]&32);key[t]=k
        if len(k)<2: continue
        s=T[t].get('shape_id') if not RTE[T[t]['route_id']][3] and not T[t]['pre'] else None
        if s and s in shp: seqs[(k,1)]=s
        else: seqs[(k,0)]=None
    def pt(s):
        if not s: return None
        l=sorted(shp[s]);p=np.array([xy(x[1],x[2]) for x in l])*[1,-1];p=p[np.concatenate([[True],np.any(np.diff(p,axis=0)!=0,axis=1)])];o=[]
        for u,v in zip(p,p[1:]):
            n=max(1,int(math.hypot(*(v-u))/.25));o.append(u+(v-u)*np.arange(n)[:,None]/n)
        o.append(p[-1:]);return np.concatenate(o)
    S=list(seqs);P_={s:pt(seqs[s]) for s in S};paths={};todo=S;links=[];li={l[0]:i for i,l in enumerate(DATA['lines'])}
    for rnd in range(5):
        with Pool(4) as p: res=p.map(job,((s[0],P_[s]) for s in todo),chunksize=20)
        nx=[];new={}
        for s,(o,need) in zip(todo,res):
            paths[s]=o
            for a,b,g,_ in need:
                k=(min(a,b),max(a,b))
                if a>b: g=g[::-1]
                if k in geo: continue
                if k not in new or len(new[k])>len(g): new[k]=g
            if need: nx.append(s)
        print('runda',rnd,'łączniki',len(new),'do poprawy',len(nx),flush=True)
        if not new: break
        # najkrótsze najpierw; dłuższe mogą się po nich okazać zbędne
        A=sorted(new.items(),key=lambda x:len(x[1]));lim=len(A[0][1])*3+40
        for k,g in A:
            if len(g)>lim and rnd<4: continue
            pp=[(ST[k[0]][1],ST[k[0]][2])]
            from shapely.geometry import LineString
            c=list(LineString([pp[0]]+g+[(ST[k[1]][1],ST[k[1]][2])]).simplify(.02).coords);e=len(E_);E_.append(k);geo[k]=c;ln=0
            for a,b in zip(c,c[1:]):
                d=math.hypot(a[0]-b[0],a[1]-b[1]);ln+=d;m=max(1,int(d/.4))
                for j in range(m): pts=np.vstack([pts,[a[0]+(b[0]-a[0])*(j+.5)/m,a[1]+(b[1]-a[1])*(j+.5)/m]]);own=np.append(own,e)
            L=np.append(L,ln);LL.append(ln);adj[k[0]][k[1]]=e;adj[k[1]][k[0]]=e;stat[k].add('n');links.append(k)
        cnt=np.maximum(1,np.bincount(own,minlength=len(L)));todo=nx
    print('ŁĄCZNIKI',len(links),[(ST[a][0] or '·',ST[b][0] or '·',round(LL[adj[a][b]],1)) for a,b in links])
    # za granicę: po torach aż do ostatniej polskiej stacji na kształcie trasy, także mijanej bez postoju
    SP=np.array([(x[1],x[2]) for x in ST]);home=np.array([bool(x[0]) and not x[3]&32 for x in ST]);AB=C.defaultdict(C.Counter);memo={}
    for t,q in info.items():
        sh=T[t].get('shape_id')
        if not sh or sh not in shp or RTE[T[t]['route_id']][3] or T[t]['pre']: continue
        for a,b,rev in [(n,n+1,True) for n in range(len(q)-1)]+[(n+1,n,False) for n in range(len(q)-1)]:
            f,v=q[a][0],q[b][0]
            if not ST[f][3]&32 or ST[v][3]&32: continue
            m=(v,f,sh,rev)
            if m not in memo:
                P=pt(sh);P=P[::-1] if rev else P;d,ii=cKDTree(P).query(SP,distance_upper_bound=.3);i0=int(np.argmin(np.hypot(*(P-SP[v]).T)))
                c=[(int(ii[n]),n) for n in range(len(ST)) if home[n] and d[n]<.3 and ii[n]>i0]
                g=max(c)[1] if c else v
                e,_=cKDTree(P).query(pts,distance_upper_bound=3);WW=(L*(1+np.bincount(own,weights=np.minimum(e,3)>.35,minlength=len(L))/cnt*4)).tolist()
                p=[v] if g==v else dij(v,g,WW,2500)
                Ls=np.hypot(*np.diff(P[i0:max(c)[0]+1],axis=0).T).sum() if c else 0;lp=sum(LL[adj[x][y]] for x,y in zip(p,p[1:])) if p else -1
                memo[m]=(tuple(p) if p else (v,),round(float(Ls)),round(lp))
            AB[(v,f)][memo[m][0]]+=1
            memo[m]
    for (v,f,sh,rev),(p,Ls,lp) in sorted({(k[0],k[1],0,0):x for k,x in memo.items()}.items()): print('ZAGR',ST[v][0],'→',ST[p[-1]][0],'→',ST[f][0],'| kształt',Ls,'tory',lp)
    AB={k:c.most_common(1)[0][0] for k,c in AB.items()}
    pickle.dump(dict(AB=AB,paths=paths,key=key,info=info,T={t:T[t] for t in info},RTE=RTE,ST=ST,geo={k:geo[k] for k in links},FE=FE,ALIAS=ALIAS,LOF=LOF,L=LL,adj=dict(adj)),open('tt2.pkl','wb'))
    un=C.Counter();rat=C.Counter()
    n=C.Counter((key[t],0 if RTE[T[t]['route_id']][3] or T[t]['pre'] else 1) for t in info)
    for s,q in paths.items():
        if not s[1]: continue
        for a,b,p in zip(s[0],s[0][1:],q):
            if b not in adj[a] and p==[a,b]: rat[('BRAK',ST[a][0],ST[b][0])]+=n[s];continue
            ln=sum(LL[adj[u][v]] for u,v in zip(p,p[1:]));ai=math.hypot(ST[a][1]-ST[b][1],ST[a][2]-ST[b][2])
            if ln>1.6*ai+3: rat[(ST[a][0],ST[b][0],round(ai),round(ln))]+=n[s]
            for u,v in zip(p,p[1:]):
                k=(min(u,v),max(u,v))
                if not stat[k]&{'a','r','n'}: un[(ST[k[0]][0],ST[k[1]][0],''.join(stat[k]))]+=n[s]
    print('NIECZYNNE',un.most_common(80));print('OBJAZDY',rat.most_common(50))
