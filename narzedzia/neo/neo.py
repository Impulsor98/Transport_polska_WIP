# Neobus: przystanki do flix.js, rozkład i przebieg do flixrj.js. Uruchamiać po polonus.py.
# Rozkład: tabele z https://neobus.pl/rozklad-jazdy (nrj.html -> tab.json), położenie przystanków: https://neobus.pl/mapa-przystankow, OpenStreetMap
import json,re,math,heapq,pickle,sys,shutil,collections as C
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString
sys.path.insert(0,'../rev');from szpic import bez
A='/home/user/mapa-kolejowa/'
def rd(f,k):t=open(f).read();return t,json.loads(re.search(r'self\.'+k+r'=([\[{].*[\]}]);?',t)[1])
for f in('flix.js','flixrj.js','packs.js'):
    t=open(A+f).read()
    if '"neo"' not in t:shutil.copy(A+f,f+'.przed') if f!='packs.js' else None
if '"neo"' not in open(A+'flix.js').read():shutil.copy(A+'packs.js','packs.js.przed')
tf,F=rd('flix.js.przed','FLIX');tr_,Rj=rd('flixrj.js.przed','FRJ');ps,mi=rd('packs.js.przed','MIASTA');FN=F['n'];st=F['st'];hub=F['hub'];lv=F['lv'];n0=len(st)
packs=re.findall(r'"k":"([a-z0-9]+)"',ps);PST={}
def pst(p):
    if p not in PST:PST[p]=json.loads(re.search(r'onPack\([^{]*(\{.*\})\)',open(A+f'bus/{packs[p]}.js').read(),re.S)[1])['st']
    return PST[p]
# F = przystanek już na mapie, P = słupek innego przewoźnika (wspólny), krotka = własne położenie
M={'WARSZAWA Dw. Zachodni':'F0','WARSZAWA Port Lotniczy Chopina':'F4','WARSZAWA Centralna':'F162','RADOM Warszawska':'F263','RADOM Słowackiego':('P45:25','Radom, ul. Słowackiego'),'IŁŻA D.A.':(133.03,92.998,'Iłża, dworzec autobusowy'),
'OSTROWIEC ŚW.':'F262','OPATÓW':'F264','ŁONIÓW':('P79:394','Łoniów, rondo'),'TARNOBRZEG':'F73','NOWA DĘBA':(168.217,176.587,'Nowa Dęba, ul. Rzeszowska'),'KOLBUSZOWA':(170.213,195.202,'Kolbuszowa, dworzec autobusowy'),
'RZESZÓW':('P10:150','Rzeszów, dworzec autobusowy Grottgera',1),'JAROSŁAW':('P59:0','Jarosław, Centrum Przesiadkowe',1),'PRZEMYŚL':'F15','MEDYKA':'F21','BOGUCHWAŁA':('P10:91','Boguchwała, Grunwald'),'BABICA':('P10:126','Babica Kolonia'),
'NIEBYLEC':('P10:309','Niebylec, Rynek'),'LUTCZA':('P10:1096','Lutcza, skrzyżowanie'),'KROSNO':'F260','MIEJSCE PIASTOWE':(170.363,263.378,'Miejsce Piastowe, rondo'),'IWONICZ ZDRÓJ':'F252','RYMANÓW':'F250','RYMANÓW ZDRÓJ':(174.95,272.68,'Rymanów-Zdrój, poczekalnia PKS'),
'RYMANÓW ZDRÓJ Góra':'F256','DOMARADZ':(181.361,245.897,'Domaradz'),'BLIZNE':(183.31,250.11,'Blizne, ośrodek zdrowia'),'STARA WIEŚ':(186.0,254.77,'Stara Wieś, kościół'),'BRZOZÓW':(186.45,256.6,'Brzozów, dworzec autobusowy'),'HUMNISKA':(188.65,258.58,'Humniska'),
'GRABOWNICA':(190.24,260.37,'Grabownica, skrzyżowanie'),'SANOK':'F78','SANOK Dmowskiego':(198.79,270.885,'Sanok, ul. Dmowskiego'),'SANOK Krakowska':(196.023,270.559,'Sanok, Dąbrówka'),'ZAGÓRZ':('P81:134','Zagórz, osiedle'),'LESKO':'F157','SOLINA':'F158','POLAŃCZYK':'F159',
'KRAKÓW MDA':'F1','KRAKÓW AIRPORT':'F7','KATOWICE':'F2','GLIWICE':'F43','WROCŁAW':'F3','MIELEC':'F74','POŁANIEC':(135.355,174.825,'Połaniec, dworzec autobusowy'),'STASZÓW':('P79:14','Staszów, Rynek'),'BUSKO ZDRÓJ':'F299','KIELCE':'F23','ŻARNÓW':('P12:62','Żarnów, Rynek'),
'PIOTRKÓW TRYB.':'F356','ŁÓDŹ':'F6'}
BIG={'Iłża','Brzozów','Połaniec','Staszów','Żarnów'}
ID={};neo=[]
for n,m in M.items():
    if isinstance(m,str):
        i=int(m[1:]);ID[n]=i
        if i not in F['pol'] or str(i) not in hub:hub.setdefault(str(i),[0])
        del st[i][5:];continue
    i=len(st);neo.append(i);ID[n]=i
    if isinstance(m[0],str):
        p,q=map(int,m[0][1:].split(':'));s=pst(p)[q];x,y,nm=s[1],s[2],m[1];h=[m[2] if len(m)>2 else 0,p,q]
        if len(m)>2: # wszystkie stanowiska tego samego dworca
            w=r'^Rzeszów D\.A\.' if n=='RZESZÓW' else r'^(Centrum Przesiadkowe|Poniatowskiego)$'
            for p2 in((10,19) if n=='RZESZÓW' else(59,81)):
                for j,t in enumerate(pst(p2)):
                    if (p2,j)!=(p,q) and re.search(w,t[0]) and math.dist(t[1:3],(x,y))<.2:h+=[p2,j]
        zaj={(v[k],v[k+1]) for v in hub.values() for k in range(1,len(v),2)};assert not [1 for k in range(1,len(h),2) if (h[k],h[k+1]) in zaj],(n,h)
        hub[str(i)]=h
    else:x,y,nm=m
    st.append([nm,round(x,3),round(y,3),0,0])
print('nowe',len(neo),{st[i][0]:hub[str(i)] for i in neo if str(i) in hub})
# tabele → kursy: gałęzie S (Sanok), K (Krosno), M (Medyka) do i z Rzeszowa oraz trzy trasy główne
T=json.load(open('tab.json'));mm=lambda s:int(s.split(':')[0])*60+int(s.split(':')[1])
def tab(t):
    o=[]
    for r in t[2:]:
        if len(r)<2 or r[0].startswith('DNI') or not r[0]:continue
        o.append((re.sub(r' - możliwa.*','',r[0]).strip().replace('MIEJSCA','MIEJSCE'),[None if '-' in v or not v else mm(v) for v in r[1:]]))
    return o
X=[t for t in T if len(t)>5 and any(r[0].startswith('DNI KURS') for r in t)];assert len(X)==7,len(X)
W1,W2,V1,V2,V3,L1,L2=map(tab,X);col=lambda t,c:{n:v[c] for n,v in t if v[c] is not None}
S=['POLAŃCZYK','SOLINA','LESKO','ZAGÓRZ','SANOK','GRABOWNICA','HUMNISKA','BRZOZÓW','STARA WIEŚ','BLIZNE','DOMARADZ','LUTCZA','NIEBYLEC','BABICA','BOGUCHWAŁA']
K=['IWONICZ ZDRÓJ','RYMANÓW ZDRÓJ','RYMANÓW','MIEJSCE PIASTOWE','KROSNO','NIEBYLEC','BABICA','BOGUCHWAŁA'];MD=['MEDYKA','PRZEMYŚL','JAROSŁAW']
S2=['BOGUCHWAŁA','BABICA','NIEBYLEC','LUTCZA','DOMARADZ','BLIZNE','STARA WIEŚ','BRZOZÓW','HUMNISKA','GRABOWNICA','SANOK','ZAGÓRZ','LESKO','SOLINA','POLAŃCZYK'];K2=['BOGUCHWAŁA','BABICA','NIEBYLEC','LUTCZA','KROSNO','MIEJSCE PIASTOWE','IWONICZ ZDRÓJ','RYMANÓW','RYMANÓW ZDRÓJ']
R0='RZESZÓW'
def do(g,br):
    o={}
    for n,b in zip('SKM',br):
        l=[(x,g[x]) for x in b if x in g]
        if n=='S' and 'SANOK' not in g or n=='K' and 'KROSNO' not in g:l=[]
        if l:o[n]=l
    return o
def zp(g): # Sanok: godziny Niebylca i Lutczy należą do kursu przez Krosno, gdy nie pasują do Domaradza
    o=do(g,(S2,K2,MD[::-1]))
    if 'S' in o:
        d=g['DOMARADZ'];o['S']=[(n,t) for n,t in o['S'] if not(n=='NIEBYLEC' and (d-t)%1440<8 or n=='NIEBYLEC' and (d-t)%1440>700 or n=='LUTCZA' and not 3<(d-t)%1440<700)]
    if not o:o['N']=[(n,g[n]) for n in('BOGUCHWAŁA','BABICA','NIEBYLEC') if n in g] # kurs kończy w Niebylcu
    return o
IN={};OUT={}
for c in range(6):g=col(W1,c);IN[g[R0]]=do(g,(S,K,MD));g=col(W2,c);OUT[g[R0]]=zp(g)
g=col(V1,4);assert g[R0]==1100;MN=do(g,(S,K,MD))['M'] # Medyka 16:10: tylko w niedzielę, do Wrocławia
g=col(V3,0);OUT[g[R0]]=zp(g)
ALL='d';kursy=[]
def trunk(t,c,wy,dni):
    g=col(t,c);r=g[R0];l=[(n,v) for n,v in((n,x[c]) for n,x in t) if v is not None]
    names=[n for n,_ in l];side=set(S)|set(K)|set(MD)|{R0}
    m=[x for x in l if x[0] not in side]
    for br,q in (IN if wy else OUT)[r].items():kursy.append((q+[(R0,r)]+m if wy else m+[(R0,r)]+q,dni))
    if wy and dni=='7':kursy.append((MN+[(R0,r)]+m,dni))
for c in range(6):trunk(W1,c,1,ALL);trunk(W2,c,0,ALL)
for c in range(5):trunk(V1,c,1,'7' if c==4 else ALL);trunk(V3,c,0,'1' if c==0 else ALL)
trunk(L1,0,1,ALL);trunk(L2,0,0,ALL)
NZ={'BRZOZÓW D.A. Plac Grunwa':'BRZOZÓW','SANOK Lipińskiego Dworzec Multimodalny 11':'SANOK','SANOK Dmowskiego/Stasica 13':'SANOK Dmowskiego','SANOK Krakowska/Dąbrówka 01':'SANOK Krakowska','RYMANÓW ZDRÓJ Góra 03':'RYMANÓW ZDRÓJ Góra','RYMANÓW ZDRÓJ 01':'RYMANÓW ZDRÓJ','RYMANÓW 04':'RYMANÓW','IWONICZ ZDRÓJ Plac Oszki 00':'IWONICZ ZDRÓJ','MIEJSCE PIASTOWE L45A':'MIEJSCE PIASTOWE','KROSNO D.A. 01 ul. Kolejowa':'KROSNO','LUTCZA L63':'LUTCZA','NIEBYLEC 01':'NIEBYLEC','BABICA L81':'BABICA','BOGUCHWAŁA Grunwald 01':'BOGUCHWAŁA','RZESZÓW D.A. ul. Grottgera':R0}
kursy.append(([(NZ.get(n,n),v[0]) for n,v in V2],ALL))
# dzień 0 = wtorek 29.12.2026
DN={'d':(1<<31)-1,'7':sum(1<<d for d in range(31) if (1+d)%7==6),'1':sum(1<<d for d in range(31) if (1+d)%7==0)}
runs=C.defaultdict(lambda:C.defaultdict(dict));used=set();sz=[]
for q,d in kursy:
    ids=tuple(ID[n]+FN for n,_ in q);t=[v for _,v in q];tm=[]
    for n in range(1,len(t)):
        x=(t[n]-t[n-1])%1440;assert x<400,(q[n-1],q[n]);tm+=[x]+([0] if n<len(t)-1 else []);sz.append((q[n-1][0],q[n][0],x));used.add((min(ids[n-1],ids[n]),max(ids[n-1],ids[n])))
    o=runs[ids][tuple(tm)];assert t[0] not in o or o[t[0]]==DN[d];o[t[0]]=DN[d]
print('kursy',len(kursy),'relacje',len(runs),'odcinki',len(used))
if sys.argv[1:]==['odcinki']:
    pickle.dump([(a,b,tuple(st[a-FN][1:3]),tuple(st[b-FN][1:3])) for a,b in sorted(used)],open('none.pkl','wb'));raise SystemExit
GP=[];GN={};GA=C.defaultdict(dict);kp=cKDTree([st[i][1:3] for i in sorted(set(ID.values()))])
def gn(x):
    k=(round(x[0]*1000),round(x[1]*1000))
    if k not in GN:GN[k]=len(GP);GP.append(x)
    return GN[k]
for w in pickle.load(open('drogi.pkl','rb')):
    bl=np.isfinite(kp.query(np.array(w),distance_upper_bound=.6)[0]);l=gn(w[0])
    for n,(p,x) in enumerate(zip(w,w[1:])):
        d=math.dist(p,x);m=int(d//.03) if bl[n] or bl[n+1] else 0
        for z in [(p[0]+(x[0]-p[0])*i/(m+1),p[1]+(x[1]-p[1])*i/(m+1)) for i in range(1,m+1)]+[x]:
            n_=gn(z)
            if n_!=l:d=math.dist(GP[n_],GP[l]);GA[l][n_]=GA[n_][l]=d;l=n_
# tylko spójna sieć: odcięte kawałki pomijamy przy szukaniu najbliższego punktu
co={};best=0
for s in list(GA):
    if s in co:continue
    co[s]=s;Q=[s];k=0
    while Q:
        u=Q.pop();k+=1
        for v in GA[u]:
            if v not in co:co[v]=s;Q.append(v)
    if k>best:best=k;gl=s
LS=[i for i in range(len(GP)) if co.get(i)==gl];kt=cKDTree([GP[i] for i in LS]);print('sieć',len(GP),best)
def way(a,b):
    (d1,s),(d2,t)=kt.query(a),kt.query(b);s,t=LS[s],LS[t];D={s:0};pv={};H=[(0,s)];done=set();T_=GP[t]
    while H:
        _,u=heapq.heappop(H)
        if u==t:break
        if u in done:continue
        done.add(u)
        for v,w in GA[u].items():
            e=D[u]+w
            if e<D.get(v,9e9):D[v]=e;pv[v]=u;heapq.heappush(H,(e+math.dist(GP[v],T_),v))
    if t not in D:return None
    g=[t]
    while g[-1]!=s:g.append(pv[g[-1]])
    return D[t]+d1+d2,[GP[x] for x in g[::-1]],d1,d2
tr=Rj['tracks'];km=Rj['km'];r1=lambda v:int(v) if v==int(v) else v
for a,b in sorted(used):
    k=f'{a},{b}'
    if k in tr and k in km:continue
    A0,B0=st[a-FN][1:3],st[b-FN][1:3];w=way(A0,B0);l=math.dist(A0,B0)
    if not w:print('BRAK',st[a-FN][0],st[b-FN][0]);km[k]=round(l*1.25,1);continue
    if w[0]>1.45*l+1 or max(w[2:])>.15:print('  sprawdź',st[a-FN][0],'→',st[b-FN][0],round(l,1),[round(x,2) for x in(w[0],*w[2:])])
    km[k]=round(w[0],1);s=list(LineString([A0]+w[1]+[B0]).simplify(.012).coords);s,_=bez(s,.02,.045);o=[];x,y=round(A0[0]*100),round(A0[1]*100)
    for u in s[1:-1]:
        dx,dy=round(u[0]*100-x,1),round(u[1]*100-y,1)
        if dx or dy:x=round(x+dx,1);y=round(y+dy,1);o+=[r1(dx),r1(dy)]
    if o:tr[k]=o
for a,b,t in sorted(set(sz)):
    i,j=sorted((ID[a]+FN,ID[b]+FN));f=km[f'{i},{j}']
    if t and f/t*60>88 or not t:print('  szybko',a,b,f,'km',t,'min',t and round(f/t*60))
out=[]
for ids,pt in runs.items():
    n=round(sum(bin(m).count('1') for v in pt.values() for m in v.values())/31,1);out.append(['Neobus',max(1,round(n)),list(ids),[[list(t),[x for s,m in sorted(v.items()) for x in(s,m)]] for t,v in pt.items()]])
dep=C.Counter()
for q,d in kursy:
    for n,_ in q:dep[ID[n]]+=1
for i in neo:st[i][4]=round(dep[i],1)
own={(h[n],h[n+1]):i for i,h in hub.items() for n in range(1,len(h),2)};left=[]
for x in mi:
    i=own.get((x[5],x[6]))
    if i is not None and int(i) in neo:lv[i]=[x[4],x[0]];print('miasto → wspólny',x[0])
    else:left.append(x)
kol=[s for s in json.load(open('../nie/D2.json'))['stations'] if s[3]&1]
for i in neo:
    if str(i) in lv:continue
    nm=st[i][0];big=nm.split(',')[0] in BIG and not any(math.dist(s[1:3],st[i][1:3])<3 for s in kol) and not any(x[0]==nm.split(',')[0] for x in left);print(nm,'miasto' if big else '',end='; ');lv[str(i)]=[3.2 if big else 9,nm.split(',')[0] if big else nm]
F['neo']=neo;Rj['neo']=out
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
open(A+'flix.js','w').write(tf[:tf.index('self.FLIX=')]+'// oraz Neobus (neo): rozkład i położenie przystanków ze strony neobus.pl, 31.12.2026\nself.FLIX='+J(F)+';\n')
open(A+'flixrj.js','w').write(tr_[:tr_.index('self.FRJ=')]+'self.FRJ='+J(Rj)+';\nif(self.onFlix)onFlix();\n')
open(A+'packs.js','w').write(re.sub(r'self\.MIASTA=\[.*\]',lambda _:'self.MIASTA='+J(left),ps))
print('\nkursów/dobę',len(kursy))
