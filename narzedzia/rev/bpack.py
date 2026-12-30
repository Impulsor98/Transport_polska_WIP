import pickle,json,re,math,os,csv,io,zipfile,collections as C,sys
sys.path.insert(0,'.');from pcfg import PK
A='/home/user/mapa-kolejowa/';O=A+'bus/';os.makedirs(O,exist_ok=True);T_='../tram/';D=math.dist
def js(f):
    s=open(f).read();return json.loads(s[s.index('{'):s.rindex('}')+1])
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
TR=js('przed/trams.js');N0=TR['n'];CT=[c[0] for c in TR['cities']];TK=TR['tracks']
bs_=open(T_+'build.py').read();NAMES=None
exec(re.search(r'^NAMES=.*?(?=^\w+=)',bs_,re.S|re.M)[0])
keys=[k for k in NAMES if os.path.exists(f'{T_}out/{k}.pkl')];X={k:pickle.load(open(f'{T_}out/{k}.pkl','rb')) for k in keys}
al=sorted(((c,k,g) for k in keys for g,c in X[k]['cnt'].items()),key=lambda t:-t[0]);ix={(k,g):N0+n for n,(_,k,g) in enumerate(al)}
assert len(al)==len(TR['st']) and all(X[k]['G'][g][0]==TR['st'][i][0] for i,(_,k,g) in enumerate(al))
def trim(L):
    r=min(.035,.2*D(L[0],L[-1]))
    def ang(a,p,q):
        u=(p[0]-a[0],p[1]-a[1]);v=(q[0]-p[0],q[1]-p[1]);return abs(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1]))
    n=next((i for i in range(1,len(L)) if D(L[i],L[0])>r),1)
    return [L[0]]+L[n:] if any(ang(*L[i:i+3])>1.1 for i in range(min(n,len(L)-2))) else L
def dp(P,tol):
    if len(P)<3: return P
    a,b=P[0],P[-1];dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;m=(0,0)
    for i in range(1,len(P)-1):
        t=max(0,min(1,((P[i][0]-a[0])*dx+(P[i][1]-a[1])*dy)/l)) if l else 0;m=max(m,(D(P[i],(a[0]+dx*t,a[1]+dy*t)),i))
    return [a,b] if m[0]<tol else dp(P[:m[1]+1],tol)[:-1]+dp(P[m[1]:],tol)
sys.setrecursionlimit(9999);dig='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ';OWN=100000;man=[];idx={};wz=15
PKS={}
for key in ['warszawa',*PK]:
    if key=='warszawa':
        x=pickle.load(open(T_+'out/bus.pkl','rb'));runs={((0,no,''),q,tm):c for (no,q,tm),c in x['runs'].items()};x['ag']=[''];x['sub']=[0];name='Warszawa';city=True
        loc={r['fare_id'][6:]:float(r['price']) for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(T_+'z/warsaw.zip').open('fare_attributes.txt'),'utf-8-sig')) if r['fare_id'].startswith('local:')}
    else: x=pickle.load(open(f'out/{key}.pkl','rb'));runs=x['runs'];city='city' in PK[key];name=PK[key].get('city') or PK[key]['name'];loc=None
    B={g:ix[key,j] for g,j in x['shared'].items() if (key,j) in ix};PKS[key]=dict(x=x,runs=runs,city=city,name=name,loc=loc,B=B,own=sorted((g for g in x['cnt'] if g not in B),key=lambda g:-x['cnt'][g]))
exec(open('scal.py').read())
exec(open('dworce.py').read())
exec(open('wcz.py').read())
for key in kol:
    p_=PKS[key];x,runs,city,name,loc,B,own=(p_[k] for k in('x','runs','city','name','loc','B','own'))
    for n,g in enumerate(own): B[g]=OWN+n
    for g,g1 in p_['same'].items(): B[g]=B[g1]
    base={'krakow':'1','poznan':'A'}.get(key);
    tp=[TR['st'][ix[key,g]-N0][1:3] for g in range(len(X[key]['G'])) if (key,g) in ix] if key in X else []
    def out(g):
        if key=='warszawa': return x['zone'].get(g)=={'2'}
        if key=='gzm': return False
        if base: return base not in x['zone'].get(g,())
        if key=='wroclaw': return ' - ' in x['G'][g][0] and not x['G'][g][0].lower().startswith('pl.')
        return city and min(D(x['G'][g][1],p) for p in tp)>(4 if key=='gdansk' else 2.5)
    S=[[x['G'][g][0],round(x['G'][g][1][0],3),round(x['G'][g][1][1],3)]+([1] if out(g) else []) for g in own]
    p_['S']=S
    for n,g in enumerate(own):
        if (key,g) in DWN: S[n][0]=DWN[key,g]
    for n,g in enumerate(own): # słupek innej paczki: jego nazwa, miejsce i strefa, a na końcu [.., strefa, właściciel, numer u właściciela]
        if g in p_['cud']:
            k2,g2=p_['cud'][g];o_=PKS[k2];m2=o_['own'].index(g2);t_=o_['S'][m2];S[n]=[*t_[:3],t_[3] if len(t_)>3 else 0,KN[k2],m2]
    XY=lambda i:S[i-OWN][1:3] if i>=OWN else TR['st'][i-N0][1:3]
    tk=[];blen={}
    for (a,b),L in x['E'].items():
        if a not in B or b not in B or B[a]==B[b]: continue
        u,v=B[a],B[b]
        if u>v: u,v=v,u;L=L[::-1]
        blen[min(a,b),max(a,b)]=sum(D(p,q) for p,q in zip(L,L[1:]))
        if f'{u},{v}' in TK: continue
        L=dp([XY(u),*trim(trim(L)[::-1])[::-1][1:-1],XY(v)],.004 if city else .007);q=[(round(p[0]*500),round(p[1]*500)) for p in L];o=[];c=q[0]
        for p in q[1:-1]:
            if p!=c:o+=[p[0]-c[0],p[1]-c[1]];c=p
        if o: tk.append([u,v,*o])
    by=C.defaultdict(C.Counter);R=C.defaultdict(list);lines=[];segs=[];rj=[];bm={};kol_=[]
    for (ln,q,tm),c in runs.items(): by[ln][q]+=sum(bin(v).count('1') for v in c.values());R[ln,q].append((tm,c))
    num=lambda s:int(re.sub(r'\D','',s) or 999)
    for ln in sorted(by,key=(lambda l:(not l[1][:1].isdigit(),l[1][:1],num(l[1]),l[1],l[0],l[2]))):
        und=C.Counter();done=set();sg=[]
        for q,n in by[ln].items(): und[min(q,q[::-1])]+=n
        for q,_ in und.most_common():
            cur=[]
            for a,b in zip(q,q[1:]):
                z=(min(a,b),max(a,b))
                if z in done:
                    if cur: sg.append(cur);cur=[]
                else: cur=cur+[b] if cur else [a,b];done.add(z)
            if cur: sg.append(cur)
        kol_.append(ln)
        m=und.most_common(1)[0][0];ag=ln[0];lines.append([ln[1],x['G'][m[0]][0]+' - '+x['G'][m[-1]][0],round(sum(blen.get(e,0) for e in done)),ag])
        for g in sg: segs.append([len(lines)-1,[B[t] for t in g]])
        for q,_ in by[ln].most_common():
            pt=[];n=0
            for tm,c in sorted(R[ln,q],key=lambda t:-sum(bin(v).count('1') for v in t[1].values())):
                o=[];last=0
                for t,ms in sorted(c.items()): o+=[t-last,bm.setdefault(ms,len(bm))];last=t;n+=ms>>wz&1
                pt.append([''.join(dig[v] for v in tm) if max(tm)<62 else list(tm),o])
            rj.append([ag,ln[1],n,[B[t] for t in q],pt])
    g=dict(st=S,tracks=tk,lines=lines,segs=segs);
    if loc: g['local']=loc
    fr_=[v for n,h_ in enumerate(own) if (key,h_) in FAR for v in(n,FAR[key,h_])]
    if fr_: g['far']=fr_
    fl_=[n for n,l_ in enumerate(kol_) if l_ in FLN.get(key,())]
    if fl_: g['fl']=fl_
    open(O+key+'.js','w').write(f'onPack("{key}",{J(g)});\n');open(O+key+'-rj.js','w').write(f'onPackRJ("{key}",{J(dict(masks=list(bm),runs=rj))});\n')
    P=[XY(i) for i in B.values()];cells={(int((px+a)//4)+100)*200+int((py+b)//4)+100 for px,py in P for a in(-1,0,1) for b in(-1,0,1)}
    man.append(dict(k=key,name=name,**({'old':PK[key]['stary']} if key in PK and 'stary' in PK[key] else {}),u=int(city or key in LOC),city=CT.index(name) if city else -1,n=len(S),l=len(lines),ag=x['ag'],sub=x['sub'],far=int(bool(FLN.get(key))),box=[round(f(p[i] for p in P),1) for f in(min,max) for i in(0,1)],cells=sorted(cells)))
    seen=C.defaultdict(list);nm=[]
    for j in B.values():
        if j<OWN: seen[TR['st'][j-N0][0]].append(tuple(TR['st'][j-N0][1:3]))
    for n,x_,y_,*_ in S: dup=len(_)>1 or any(D((x_,y_),p)<.6 for p in seen[n]);seen[n].append((x_,y_));nm.append('' if dup or (key,own[len(nm)]) in DWC else n)
    idx[key]=dict(s='|'.join(nm),l=[[l[0],l[1]] for l in lines]);assert not any('|' in s[0] for s in S)
    print(key,'poza strefą',sum(len(s)>3 and s[3] for s in S),'scalone',len(p_['cud']),len(p_['same']),len(p_['tram']),len(S),'przyst',len(lines),'linii',os.path.getsize(O+key+'.js')//1024,os.path.getsize(O+key+'-rj.js')//1024,'kB; komórek',len(cells))
man.sort(key=lambda m:KN[m['k']])
open(A+'packs.js','w').write('// Paczki autobusowe: co gdzie jest i kiedy doczytać. Pliki bus/*.js powstają z rozkładów GTFS przewoźników; przebieg ulic OpenStreetMap (ODbL)\nself.PACKS='+J(man)+';\n// miasta bez kolei: [nazwa, przystanek, x, y, poziom, paczka, numer]\nself.MIASTA='+J([[t[0],t[1][0],round(t[1][1][0],3),round(t[1][1][1],3),t[4],KN[t[2]],PKS[t[2]]['own'].index(t[3])] for t in TOWNS_])+';\n')
open(O+'spis.js','w').write('onSpis('+J(idx)+');\n')
# FlixBus zaraz po tramwajach
fx,fr=js('przed/flix.js'),js('przed/flixrj.js');old=fx['n'];new=N0+len(TR['st']);m=lambda i:int(i) if int(i)<old else int(i)-old+new
fx['n']=new;[s_.__setitem__(0,NAZ.get(s_[0],s_[0])) for s_ in fx['st']];fx['alias']={str(m(k)):v for k,v in fx['alias'].items()};mk=lambda k:','.join(str(m(a)) for a in k.split(','))
fr['tracks']={mk(k):v for k,v in fr['tracks'].items()};fr['km']={mk(k):v for k,v in fr['km'].items()}
for r in fr['runs']: r[2]=[m(i) for i in r[2]]
h=lambda f:open('przed/'+f).read().split('self.')[0]
fx['lv']={i:v for i,v in FLV.items()};fx['hub']={i:[t,*[z for k,g in m for z in(KN[k],PKS[k]['own'].index(g))]] for i,(t,m) in HUB.items() if m}
for s_ in fx['st']:
    if len(s_)>5:
        for z_ in s_[5][1]: z_[1]=NAZ.get(z_[1],z_[1])
open(A+'flix.js','w').write(h('flix.js')+'self.FLIX='+J(fx)+';\n');open(A+'flixrj.js','w').write(h('flixrj.js')+'self.FRJ='+J(fr)+';\nif(self.onFlix)onFlix();\n')
print('razem przystanków',sum(p['n'] for p in man),'linii',sum(p['l'] for p in man),{f:os.path.getsize(A+f)//1024 for f in('packs.js','bus/spis.js','flix.js')},'flix baza',old,'→',new,'alias',list(fx['alias'].items())[:3])
