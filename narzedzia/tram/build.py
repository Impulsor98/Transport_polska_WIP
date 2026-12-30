import pickle,json,os,re,math,collections as C
P='/home/user/mapa-kolejowa/'
s=open(P+'data.js').read();i,j=s.index('{'),s.rindex('}')+1;D=json.loads(re.sub(r',\s*([}\]])',r'\1',s[i:j]));N0=len(D['stations']);L0=len(D['lines'])
NAMES=dict(warszawa=('Warszawa','#C2410C'),krakow=('Kraków','#1D6FB8'),lodz=('Łódź','#B4530A'),wroclaw=('Wrocław','#2F7D4F'),poznan=('Poznań','#3B7A1E'),gdansk=('Gdańsk','#B3294E'),gzm=('Śląsk i Zagłębie','#A3421F'),szczecin=('Szczecin','#2368A0'),bydgoszcz=('Bydgoszcz','#A8323A'),torun=('Toruń','#7A5AA8'),czestochowa=('Częstochowa','#0F766E'),olsztyn=('Olsztyn','#2E7D6B'),elblag=('Elbląg','#8A4B9E'),gorzow=('Gorzów Wielkopolski','#9A3412'),grudziadz=('Grudziądz','#7C4A1E'))
# bilety normalne: [minuty, zł] albo jeden przejazd {"one": zł}
FARES={'Kraków':[[15,4],[30,6],[60,8],[90,9]],'Wrocław':[[15,3.2],[30,4],[60,5.2]],'Poznań':[[15,5],[45,7],[90,9]],'Łódź':[[20,4.4],[40,5.6],[80,6.8]],'Gdańsk':[[75,6]],'Śląsk i Zagłębie':[[20,4.6],[40,5.6],[120,7]],'Szczecin':[[15,3],[30,4],[60,6],[120,7]],'Toruń':[[60,5],[90,8]],'Bydgoszcz':{'one':3.8},'Olsztyn':{'one':4},'Gorzów Wielkopolski':{'one':5},'Częstochowa':{'one':5}}
keys=[k for k in NAMES if os.path.exists(f'out/{k}.pkl')];X={k:pickle.load(open(f'out/{k}.pkl','rb')) for k in keys}
al=sorted(((c,k,g) for k in keys for g,c in X[k]['cnt'].items()),key=lambda t:-t[0]);ix={(k,g):N0+n for n,(_,k,g) in enumerate(al)}
st=[[X[k]['G'][g][0],round(X[k]['G'][g][1][0],3),round(X[k]['G'][g][1][1],3),keys.index(k)] for _,k,g in al]
def trim(L): # tor wracający pod sam przystanek: zetnij pierwsze metry, jeśli zaraz po nich zawraca
    r=min(.035,.2*math.dist(L[0],L[-1]))
    def ang(a,p,q):
        u=(p[0]-a[0],p[1]-a[1]);v=(q[0]-p[0],q[1]-p[1]);return abs(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1]))
    n=next((i for i in range(1,len(L)) if math.dist(L[i],L[0])>r),1)
    return [L[0]]+L[n:] if any(ang(*L[i:i+3])>1.1 for i in range(min(n,len(L)-2))) else L
tracks={};lines=[];segs=[];cities=[];masks={};wz=15;tr=[];mx=0
nk=lambda s:(int(re.sub(r'\D','',s) or 999),s)
for ci,k in enumerate(keys):
    x=X[k];sub=x.get('sub',0);cities.append([*NAMES[k],sub,0 if x['runs'] else 1])
    for (a,b),L in x['E'].items():
        if (k,a) not in ix or (k,b) not in ix: continue
        u,v=ix[k,a],ix[k,b]
        if u>v: u,v=v,u;L=L[::-1]
        A,B=[(st[z-N0][1],st[z-N0][2]) for z in (u,v)];mid=trim(trim(L)[::-1])[::-1][1:-1];L=[L[0],*mid,L[-1]]
        q=[(round(p[0]*500),round(p[1]*500)) for p in L];q[0]=(round(st[u-N0][1]*500),round(st[u-N0][2]*500));o=[];c=q[0]
        for p in q[1:-1]:
            if p!=c:o+=[p[0]-c[0],p[1]-c[1]];c=p
        tracks[f'{u},{v}']=o
    if not x['runs']:
        E_=[sorted((ix[k,a],ix[k,b])) for a,b in x['E']];lines.append(['','Pętla Rządz - Pętla Tarpno',ci,round(sum(math.dist(p,q) for L in x['E'].values() for p,q in zip(L,L[1:])))])
        nb=C.defaultdict(list)
        for u,v in E_:nb[u].append(v);nb[v].append(u)
        name={ix[k,g]:x['G'][g][0] for g in range(len(x['G']))};s0=next(i for i,n in name.items() if n=='Pętla Rządz');left={tuple(e) for e in E_}
        def go(u):
            r=[u]
            while True:
                o=[v for v in nb[u] if tuple(sorted((u,v))) in left]
                if not o: return r
                v=max(o,key=lambda v:len(nb[v])>1);left.discard(tuple(sorted((u,v))));r.append(v);u=v
        q=go(s0);segs.append([L0+len(lines)-1,q])
        while left: segs.append([L0+len(lines)-1,go(next(iter(left))[0])])
    by=C.defaultdict(C.Counter);R=C.defaultdict(list)
    for (no,q,tm),c in x['runs'].items(): by[no][q]+=sum(bin(v).count('1') for v in c.values());R[no,q].append((tm,c))
    for no in sorted(by,key=nk):
        vs=by[no].most_common();tot=sum(n for _,n in vs);done=set();sg=[]
        und=C.Counter()
        for q,n in vs: und[min(q,q[::-1])]+=n
        for q,_ in und.most_common():
            e=[(min(a,b),max(a,b)) for a,b in zip(q,q[1:])];cur=[]
            for (a,b),z in zip(zip(q,q[1:]),e):
                if z in done:
                    if cur: sg.append(cur);cur=[]
                else: cur=cur+[b] if cur else [a,b];done.add(z)
            if cur: sg.append(cur)
        m=und.most_common(1)[0][0];km=0
        for a,b in done:
            L=x['E'][(a,b)];km+=sum(math.dist(p,q) for p,q in zip(L,L[1:]))
        lines.append([no,x['G'][m[0]][0]+' - '+x['G'][m[-1]][0],ci,round(km)])
        for g in sg: segs.append([L0+len(lines)-1,[ix[k,t] for t in g]])
        for q,_ in vs:
            pt=[];n=0
            for tm,c in sorted(R[no,q],key=lambda t:-sum(bin(v).count('1') for v in t[1].values())):
                o=[];last=0
                for t,ms in sorted(c.items()): 
                    mi=masks.setdefault(ms,len(masks));o+=[t-last,mi];last=t;n+=ms>>wz&1
                assert all(0<=v<100 for v in tm),(k,no,max(tm));mx=max(mx,*tm);w=[v for v in tm];pt.append([''.join('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[min(v,61)] for v in w),o])
            tr.append([ci,no,n,[ix[k,t]-N0 for t in q],pt])
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
assert N0+len(st)<10000
open(P+'trams.js','w').write('// Tramwaje: przystanki, tory i linie. Źródła: rozkłady miast (GTFS), tory OpenStreetMap / Overture Maps (ODbL)\nself.TRAM='+js(dict(n=N0,l=L0,cities=cities,st=st,tracks=tracks,lines=lines,segs=segs,fares=FARES))+';\n')
open(P+'tramrj.js','w').write('// Rozkład tramwajów na te same dni co kolejowy\nself.TRJ='+js(dict(masks=list(masks),runs=tr))+';\nif(self.onTrams)self.onTrams();\n')
print(len(st),'przystanków',len(lines),'linii',len(tracks),'odcinków',len(tr),'przebiegów',len(masks),'masek; max jazda',mx,{f:os.path.getsize(P+f)//1024 for f in('trams.js','tramrj.js')})
# --- autobusy ZTM Warszawa: osobne pliki, przystanki wspólne z tramwajem mają jego numer
import csv,io,zipfile
x=pickle.load(open('out/bus.pkl','rb'));N1=N0+len(st);L1=L0+len(lines);B={g:ix['warszawa',j] for g,j in x['shared'].items() if ('warszawa',j) in ix}
o_=sorted((g for g in x['cnt'] if g not in B),key=lambda g:-x['cnt'][g]);P2={}
for n,g in enumerate(o_): B[g]=N1+n
xyz=lambda i,g:(st[i-N0][1],st[i-N0][2]) if i<N1 else (round(x['G'][g][1][0],3),round(x['G'][g][1][1],3))
bst=[[x['G'][g][0],*xyz(N1,g),1 if x['zone'].get(g)=={'2'} else 0] for g in o_]
def dp(P,tol):
    if len(P)<3: return P
    a,b=P[0],P[-1];dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;m=(0,0)
    for i in range(1,len(P)-1):
        t=max(0,min(1,((P[i][0]-a[0])*dx+(P[i][1]-a[1])*dy)/l)) if l else 0;m=max(m,(math.dist(P[i],(a[0]+dx*t,a[1]+dy*t)),i))
    return [a,b] if m[0]<tol else dp(P[:m[1]+1],tol)[:-1]+dp(P[m[1]:],tol)
bt={};blen={}
for (a,b),L in x['E'].items():
    if a not in B or b not in B or a==b: continue
    u,v=B[a],B[b];ga,gb=a,b
    if u>v: u,v=v,u;ga,gb=b,a;L=L[::-1]
    A,Z=xyz(u,ga),xyz(v,gb);blen[min(a,b),max(a,b)]=sum(math.dist(p,q) for p,q in zip(L,L[1:]))
    if f'{u},{v}' in tracks: continue
    L=dp([A,*trim(trim(L)[::-1])[::-1][1:-1],Z],.004);q=[(round(p[0]*500),round(p[1]*500)) for p in L];o=[];c=q[0]
    for p in q[1:-1]:
        if p!=c:o+=[p[0]-c[0],p[1]-c[1]];c=p
    if o: bt[f'{u},{v}']=o
loc={r['fare_id'][6:]:float(r['price']) for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile('z/warsaw.zip').open('fare_attributes.txt'),'utf-8-sig')) if r['fare_id'].startswith('local:')}
bl=[];bs=[];btr=[];bm={};by=C.defaultdict(C.Counter);R=C.defaultdict(list)
for (no,q,tm),c in x['runs'].items(): by[no][q]+=sum(bin(v).count('1') for v in c.values());R[no,q].append((tm,c))
for no in sorted(by,key=lambda s:(not s[0].isdigit(),s[0],int(re.sub(r'\D','',s)))):
    und=C.Counter();done=set();sg=[]
    for q,n in by[no].items(): und[min(q,q[::-1])]+=n
    for q,_ in und.most_common():
        cur=[]
        for a,b in zip(q,q[1:]):
            z=(min(a,b),max(a,b))
            if z in done:
                if cur: sg.append(cur);cur=[]
            else: cur=cur+[b] if cur else [a,b];done.add(z)
        if cur: sg.append(cur)
    m=und.most_common(1)[0][0];bl.append([no,x['G'][m[0]][0]+' - '+x['G'][m[-1]][0],round(sum(blen.get(e,0) for e in done))])
    for g in sg: bs.append([L1+len(bl)-1,[B[t] for t in g]])
    for q,_ in by[no].most_common():
        pt=[];n=0
        for tm,c in sorted(R[no,q],key=lambda t:-sum(bin(v).count('1') for v in t[1].values())):
            o=[];last=0
            for t,ms in sorted(c.items()): o+=[t-last,bm.setdefault(ms,len(bm))];last=t;n+=ms>>wz&1
            assert all(0<=v<62 for v in tm),(no,tm);pt.append([''.join('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[v] for v in tm),o])
        btr.append([0,no,n,[B[t]-N0 for t in q],pt])
assert N1+len(bst)<10000 and cities[0][0]=='Warszawa'
open(P+'buses.js','w').write('// Autobusy ZTM Warszawa: przystanki i trasy. Źródła: rozkład ZTM (GTFS), OpenStreetMap (ODbL)\nself.BUS='+js(dict(n=N1,l=L1,st=bst,tracks=bt,lines=bl,segs=bs,local=loc))+';\n')
open(P+'busrj.js','w').write('// Rozkład autobusów ZTM Warszawa\nself.BRJ='+js(dict(masks=list(bm),runs=btr))+';\nif(self.onBuses)self.onBuses();\n')
print('autobusy',len(bst),'nowych przystanków',len(x['shared']),'wspólnych',len(bl),'linii',len(bt),'odcinków',len(bm),'masek',{f:os.path.getsize(P+f)//1024 for f in('buses.js','busrj.js')},'strefa 2:',sum(s[3] for s in bst))
