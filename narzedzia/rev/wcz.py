# miasteczka bez kolei (LV: poziom, od którego widać znak) i przystanki z dala od kolei (FAR)
RAIL=[(s[1],s[2]) for s in js(A+'data.js')['stations'] if s[3]&1 and not s[3]&(128|32|1024)]
def dr(p): return min(D(p,r) for r in RAIL)
MIA=[(n,pop,(x,y)) for n,c,pop,x,y in pickle.load(open('miasta.pkl','rb')) if dr((x,y))>4.5]
FAR={};own_={k:[g for g in PKS[k]['own'] if g not in PKS[k]['cud']] for k in PKS}
allp=[(PKS[k]['x']['G'][g][1],PKS[k]['x']['cnt'].get(g,0),k,g) for k in PKS for g in own_[k]]
sg=C.defaultdict(list);dl=[];dal=set();sg_all=[]
for q in allp:
    d=dr(q[0])
    if d>5: dal.add((q[2],q[3]))
    sg_all.append(q)
    sg[int(q[0][0]//5),int(q[0][1]//5)].append(q)
# wcześniej pokazujemy całe linie regionalne, których większość leży z dala od kolei i od dużych miast
DUZE=[(x,y,45 if pop>1e6 else 18) for n,c,pop,x,y in pickle.load(open('miasta.pkl','rb')) if pop>=250000];FLN={};wl=set()
for k in PKS:
    if PKS[k]['city'] or k in LOC: continue
    G_=PKS[k]['x']['G'];ls=C.defaultdict(set)
    for (ln,t,_2) in PKS[k]['runs']: ls[ln]|=set(t)
    far_=lambda g:dr(G_[g][1])>5
    FLN[k]=set()
    for ln,t in ls.items():
        if sum(map(far_,t))>=.55*len(t) and sum(any(D(G_[g][1],c[:2])<c[2] for c in DUZE) for g in t)<.3*len(t): FLN[k].add(ln);wl|={(k,g) for g in t}
dl=[q for q in sg_all if (q[2],q[3]) in wl]
for q in dl: # im dalej do ważniejszego przystanku, tym wcześniej widać
    p=q[0];w=(q[1],q[2],q[3]);d=6
    for a in(-1,0,1):
        for b in(-1,0,1):
            for r in sg[int(p[0]//5)+a,int(p[1]//5)+b]:
                if (r[1],r[2],r[3])>w: d=min(d,D(p,r[0]))
    FAR[q[2],q[3]]=max(14,min(165,round(62/max(d,.05))))
FLV={};TOWNS_=[];bez_=[]
lev=lambda pop:1.25 if pop>=15000 else 2 if pop>=7000 else 3.2
# główny przystanek miejscowości: razem wszyscy przewoźnicy i oba kierunki (ta sama nazwa do 250 m); liczą się linie, kursy i bliskość środka
ow=lambda k,g:PKS[k]['cud'].get(g,(k,PKS[k]['same'].get(g,g)));ile=C.Counter();lin=C.defaultdict(set)
for k in PKS:
    for (ln,q,_2),c_ in PKS[k]['runs'].items():
        n_=sum(bin(v&127).count('1') for v in c_.values())
        for g in set(q):
            w=ow(k,g);ile[w]+=n_
            if n_: lin[w].add((k,ln))
wsz=C.defaultdict(list)
for k in PKS:
    for g in own_[k]: q=PKS[k]['x']['G'][g];wsz[int(q[1][0]//5),int(q[1][1]//5)].append((q[1],q[0],k,g))
for n,pop,p in sorted(MIA,key=lambda t:-t[1]):
    fl=[(not(HUB.get(i,(0,))[0]),D(p,t[1:3]),i) for i,t in enumerate(FX0['st']) if not t[3]&32 and len(t)<6 and D(p,t[1:3])<2.5 and dr(t[1:3])>4]
    if fl: FLV[min(fl)[2]]=[lev(pop),n];continue
    bl=[t for a in(-1,0,1) for b in(-1,0,1) for t in wsz[int(p[0]//5)+a,int(p[1]//5)+b] if D(p,t[0])<2];c=[]
    for q,nz,k,g in bl:
        gr_=[t for t in bl if t[1]==nz and D(q,t[0])<.25];L_=set().union(*(lin[t[2:]] for t in gr_));K_=sum(ile[t[2:]] for t in gr_)
        if K_: c.append((len(L_)**.7*K_**.5*(4.5 if DW.search(nz) else 1.4 if re.search('rynek|centrum(?! handl)|plac|pl\\.',nz,re.I) else 1)*(.4 if re.search(r'\d{4}',nz) else 1)/(.5+D(p,q)),ile[k,g],k,g,len(L_),K_))
    if not c: bez_.append(n);continue
    c=max(c);k,g=c[2:4];TOWNS_.append([n,PKS[k]['x']['G'][g],k,g,lev(pop),c[4],c[5]])
print('linie wcześniej',{k:len(v) for k,v in FLN.items() if v});print('miast bez kolei',len(MIA),'FlixBus',len(FLV),'autobus',len(TOWNS_),'bez danych',len(bez_),bez_[:12]);print([(t[0],t[1][0],t[2]) for t in TOWNS_][:45]);print('z dala od kolei',len(FAR),C.Counter(min(170,v//20*20) for v in FAR.values()),C.Counter(k for k,_ in FAR).most_common(8))
