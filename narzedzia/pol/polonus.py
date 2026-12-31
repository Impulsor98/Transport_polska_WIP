# PKS Polonus: przystanki do flix.js, rozkład i przebieg do flixrj.js. Uruchamiać po kand.py (kand.pkl) i po każdej przebudowie warstwy FlixBusa.
import pickle,json,re,math,heapq,collections as C
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from rozklad import T
S,pos,al=pickle.load(open('kand.pkl','rb'));A='/home/user/mapa-kolejowa/'
F=json.loads(re.search(r'self\.FLIX=(\{.*\})',open('flix_przed.js').read())[1]);Rj=json.loads(re.search(r'self\.FRJ=(\{.*\})',open('flixrj_przed.js').read())[1])
ps=open('packs_przed.js').read();packs=re.findall(r'"k":"([a-z0-9]+)"',ps);FN=F['n'];dz=re.compile
G=lambda p,n:(packs.index(p),n)
# F = przystanek już na mapie w warstwie dalekobieżnej, P = słupek innego przewoźnika (wspólny), O = położenie z OpenStreetMap, M = środek miejscowości (przybliżone)
M={'Warszawa Zachodnia':'F0','Warszawa Wschodnia':('P0:300','Warszawa, Dworzec Wschodni'),'Warszawa Wileńska':('P0:130','Warszawa, Dworzec Wileński'),
'Ostrów Mazowiecka, dworzec':'F71','Łomża, dworzec':'F31','Kolno, dworzec':('P7:1029','Kolno, dworzec autobusowy',1),'Pisz, Klementowskiego':('P11:251','Pisz, ul. Klementowskiego'),'Ruciane-Nida, dworzec':'F274',
'Ukta':'M','Mikołajki, plac Kościelny':'F272','Ryn, plac Wolności':'F115','Wilkasy':'F275','Giżycko, Kolejowa':'F116','Warszawa Centralna':'F162','Warszawa Marymont':'F16','Płońsk, dworzec':'F54','Drobin':'F98',
'Sierpc, Konstytucji 3 Maja':'M','Rypin, dworzec':'M','Brodnica, Sądowa':'F101','Jabłonowo Pomorskie, Grudziądzka':'F102','Radzyń Chełmiński, plac Towarzystwa Jaszczurczego':'F103','Grudziądz, dworzec kolejowy':'F26',
'Czerwińsk nad Wisłą':('O69.41,-45.01','Czerwińsk nad Wisłą'),'Wyszogród, Mickiewicza':'M','Płock, dworzec':'F36','Włocławek, dworzec':('P84:1','Włocławek, Centrum Przesiadkowe'),'Ciechocinek, dworzec':'F33','Toruń, dworzec':'F19','Inowrocław, dworzec':('O-72.32,-89.75','Inowrocław, dworzec kolejowy'),
'Łódź, Fabryczna':'?F6','Poddębice, Łęczycka':('P12:1','Poddębice, ul. Łęczycka'),'Uniejów, Kilińskiego':('P12:658','Uniejów, ul. Kilińskiego'),'Turek, Dworcowa':('P13:505','Turek, dworzec autobusowy',1),'Tuliszków':('P13:653','Tuliszków, dworzec autobusowy'),'Konin, dworzec':'F69',
'Grójec, aleja Niepodległości':('O107.41,15.11','Grójec, al. Niepodległości'),'Białobrzegi, Poświętna':'M','Radom, Warszawska rondo':'F263','Radom, Kusocińskiego':('P45:196','Radom, ul. Kusocińskiego'),'Radom, dworzec':'F39','Skarżysko-Kamienna, Krakowska':'M','Kielce, dworzec':'F23','Busko-Zdrój, Waryńskiego':'F299',
'Stopnica, Piotrowskiego':('O112.26,173.82','Stopnica, ul. Piotrowskiego'),'Szczucin, Rynek':'M','Dąbrowa Tarnowska, Joselewicza':('P8:702','Dąbrowa Tarnowska, ul. Joselewicza'),'Tarnów, dworzec':'F175','Czchów':'F110','Łososina Dolna':('O90.8,251.38','Łososina Dolna, centrum'),'Nowy Sącz, dworzec':'F81','Łabowa':('O106.56,275.2','Łabowa, centrum'),'Krynica-Zdrój, centrum':'F82','Krynica-Zdrój, dworzec PKP':('O113.54,288.33','Krynica-Zdrój, dworzec'),
'Rawa Mazowiecka, dworzec':('P12:135','Rawa Mazowiecka, dworzec autobusowy',1),'Tomaszów Mazowiecki, dworzec':('P12:373','Tomaszów Mazowiecki, dworzec autobusowy',1),'Piotrków Trybunalski, dworzec':('O26.48,65.61','Piotrków Trybunalski, dworzec autobusowy'),'Bełchatów, węzeł przesiadkowy':'M','Osjaków, zajazd':'M','Wieluń, dworzec':'F155','Wieruszów, Wrocławska':('O-79.04,78.3','Wieruszów, dworzec autobusowy'),'Kępno, Broniewskiego':('O-90.39,80.02','Kępno, ul. Broniewskiego'),'Syców, Kolejowa':'M','Oleśnica, dworzec':('P15:0','Oleśnica, dworzec autobusowy',1),'Wrocław, dworzec':'F3',
'Ząbkowice Śląskie, dworzec':('P82:8','Ząbkowice Śląskie, al. Niepodległości'),'Kłodzko, plac Jedności':'M','Kłodzko, Kościuszki':'F61','Polanica-Zdrój, dworzec':'F84','Szczytna, Sienkiewicza':('O-195.51,176.74','Szczytna, ul. Sienkiewicza'),'Duszniki-Zdrój':'F146','Kudowa-Zdrój, Główna':'F85','Kudowa-Zdrój, 1 Maja':'M',
'Warszawa Bonifraterska':('O116.365,-28.756','Warszawa, ul. Bonifraterska'),'Warszawa Rondo Starzyńskiego':('P0:907','Warszawa, Rondo Starzyńskiego'),'Legionowo, Sielankowa':('P0:1038','Legionowo, ul. Sielankowa'),'Pułtusk, Nowy Rynek':'F273','Maków Mazowiecki, Moniuszki':'M','Maków Mazowiecki, Przasnyska':'M','Szczuki, Krasiniec':'M','Przasnysz, dworzec':('O108.58,-113.38','Przasnysz, dworzec autobusowy'),'Chorzele, dworzec':('O109.48,-140.64','Chorzele, plac Dworcowy'),'Wielbark, Jagiełły':'M','Szczytno, dworzec':('P11:166','Szczytno, dworzec',1),'Dźwierzuty, Sienkiewicza':'M','Biskupiec, dworzec':('P11:5','Biskupiec, dworzec autobusowy',1),'Sorkwity':('P11:781','Sorkwity'),'Mrągowo, dworzec':'F114','Warszawa Gdańska':('O116.175,-28.739','Warszawa, Dworzec Gdański'),'Warszawa Białołęka-Ratusz':('P0:10','Warszawa, Białołęka-Ratusz'),
'Zegrze Południowe':('P0:2333','Zegrze Południowe'),'Zegrze, Juzistek':'M','Laski':'M','Stary Szelków':'M','Łaś':'M','Różan, Przemysłowa':'F277','Młynarze':'M','Ostrołęka, Grabowo':('O153.42,-119.4','Ostrołęka, Grabowo'),'Ostrołęka, Mostowa':('O155.71,-121.16','Ostrołęka, ul. Mostowa'),'Ostrołęka, dworzec':'F113','Kadzidło, dworzec':'M','Łyse':('O154.95,-151.96','Łyse'),'Myszyniec, dworzec':'F276','Rozogi, Rynek':'M','Spychowo':'M','Stare Kiełbonki':('P11:822','Stare Kiełbonki'),'Mojtyny':('P11:819','Mojtyny'),'Nawiady':('P11:387','Nawiady'),'Piecki, Zwycięstwa':('P11:53','Piecki, ul. Zwycięstwa'),'Szestno':'M','Wilkowo':'M','Kętrzyn, Dworcowa':'M',
'Serock, centrum':('O121.27,-57.33','Serock, centrum'),'Bogate':'M','Szczytno, Pasymska':('P61:43','Szczytno, ul. Pasymska'),'Pasym, Rynek':('P11:426','Pasym, Rynek'),'Olsztyn, dworzec':'F45','Legionowo, Sobieskiego':('P0:898','Legionowo, ul. Sobieskiego'),'Legionowo, osiedle Piaski':('P0:1111','Legionowo, osiedle Piaski'),
'Babsk':('O71.85,18.05','Babsk'),'Zubki Duże':'M','Wólka Jagielczyńska':'M','Czerniewice':'M','Lechów':'M','Emilianów':'M','Lubochnia Dworska, Tomaszowska':('P32:338','Lubochnia, ul. Tomaszowska'),
'Tomaszów Mazowiecki, Warszawska – Szeroka':('P32:11','Tomaszów Mazowiecki, ul. Warszawska'),'Tomaszów Mazowiecki, Warszawska – Galeria':('P32:1','Tomaszów Mazowiecki, Galeria'),'Tomaszów Mazowiecki, św. Antoniego – PSS':('P32:106','Tomaszów Mazowiecki, ul. św. Antoniego'),'Tomaszów Mazowiecki, św. Antoniego – Sikorskiego':('P32:8','Tomaszów Mazowiecki, ul. Sikorskiego'),'Tomaszów Mazowiecki, Arena Lodowa':('O49.76,53.31','Tomaszów Mazowiecki, Arena Lodowa')}
W_={'Szeroka':'Grota-Roweckiego','Galeria':'Konstytucji 3 Maja','PSS':'DH Tomasz','Sikorskiego':'Głowackiego'} # ten sam przystanek w drugą stronę
for a,b in W_.items():
    k=next(x for x in M if x.startswith('Tomaszów') and x.endswith(a));M[next(x for x in S if x.startswith('Tomaszów') and x.endswith(b))]='='+k
NM={'Rypin, dworzec':'Rypin, dworzec autobusowy','Kadzidło, dworzec':'Kadzidło, dworzec','Sierpc, Konstytucji 3 Maja':'Sierpc, ul. Konstytucji 3 Maja','Wyszogród, Mickiewicza':'Wyszogród, ul. Mickiewicza','Białobrzegi, Poświętna':'Białobrzegi, ul. Poświętna','Skarżysko-Kamienna, Krakowska':'Skarżysko-Kamienna, ul. Krakowska','Syców, Kolejowa':'Syców, ul. Kolejowa','Kudowa-Zdrój, 1 Maja':'Kudowa-Zdrój, ul. 1 Maja','Maków Mazowiecki, Moniuszki':'Maków Mazowiecki, ul. Moniuszki','Maków Mazowiecki, Przasnyska':'Maków Mazowiecki, ul. Przasnyska','Wielbark, Jagiełły':'Wielbark, ul. Jagiełły','Dźwierzuty, Sienkiewicza':'Dźwierzuty, ul. Sienkiewicza','Kętrzyn, Dworcowa':'Kętrzyn, ul. Dworcowa'}
al={s+i if s in 'FP' else None:(x,y,nm) for f,x,y,s,i,nm in al}
town=lambda n:'Warszawa' if n.startswith('Warszawa') else n.split(',')[0]
st=F['st'];n0=len(st);ID={};pol=[];hub=F['hub'];lv=F['lv'];przyb=[]
for n in S:
    m=M[n]
    if m[0]=='=':ID[n]=ID[m[1:]];continue
    if m=='?F6':m='F%d'%next(i for i,s in enumerate(st) if s[0].startswith('Łódź, dworzec'))
    if isinstance(m,str) and m[0]=='F':
        i=int(m[1:]);a=town(n)[:5];assert st[i][0].startswith(a),(n,st[i]);hub.setdefault(str(i),[0]);ID[n]=i;del st[i][5:];continue # Polonus jeździ cały rok, więc przystanek nie jest już sezonowy
    fl=0
    if m=='M':x,y=pos[town(n)];nm=NM.get(n,n);fl=4;przyb.append(n)
    elif m[0][0]=='O':x,y=map(float,m[0][1:].split(','));nm=m[1]
    else:x,y,_=al[m[0]];nm=m[1]
    i=len(st);st.append([nm,round(x,3),round(y,3),fl,0]);pol.append(i);ID[n]=i
    if m!='M' and m[0][0]=='P':p,q=m[0][1:].split(':');hub[str(i)]=[m[2] if len(m)>2 else 0,int(p),int(q)]
print('nowe przystanki',len(pol),'wspólne z innymi',sum(str(i) in hub for i in pol),'już były',len({v for v in ID.values() if v<n0}),'przybliżone',len(przyb))
if __import__('sys').argv[1:]==['odcinki']:
    o=set()
    for kod,k,dni,l in T:
        for c_ in range(len(dni)):
            q=[ID[r[0]] for r in l if r[1+c_]!='-']
            o|={(min(a,b),max(a,b)) for a,b in zip(q,q[1:])}
    pickle.dump([(a,b,tuple(st[a][1:3]),tuple(st[b][1:3])) for a,b in sorted(o) if f'{a+FN},{b+FN}' not in Rj['km']],open('none.pkl','wb'));raise SystemExit
# drogi
PT=[];N={};adj=C.defaultdict(dict)
def nd(x):
    k=(round(x[0]/.06),round(x[1]/.06))
    if k not in N:N[k]=len(PT);PT.append(x)
    return N[k]
for w in pickle.load(open('../../flix/roads.pkl','rb'))+pickle.load(open('../../flix/pl.pkl','rb'))+pickle.load(open('drogi.pkl','rb')):
    l=nd(w[0])
    for x in w[1:]:
        n=nd(x)
        if n!=l:d=math.dist(PT[n],PT[l]);adj[l][n]=adj[n][l]=min(d,adj[l].get(n,9e9));l=n
kt=cKDTree(PT)
for a,b in kt.query_pairs(.12):
    if b not in adj[a]:adj[a][b]=adj[b][a]=math.dist(PT[a],PT[b])+.02
# miejscowości: przystanek na najbliższej drodze krajowej lub wojewódzkiej
for n in przyb:
    i=ID[n];d,j=kt.query(st[i][1:3])
    if d<1.5:st[i][1],st[i][2]=round(PT[j][0],3),round(PT[j][1],3)
    print('  ',n,'do drogi',round(d,2),end=';')
print()
def way(a,b):
    (d1,s),(d2,t)=kt.query(a),kt.query(b);D={s:0};pv={};H=[(0,s)];done=set()
    while H:
        _,u=heapq.heappop(H)
        if u==t:break
        if u in done:continue
        done.add(u)
        for v,w in adj[u].items():
            e=D[u]+w
            if e<D.get(v,9e9):D[v]=e;pv[v]=u;heapq.heappush(H,(e+math.dist(PT[v],PT[t]),v))
    if t not in D:return None
    g=[t]
    while g[-1]!=s:g.append(pv[g[-1]])
    return D[t]+d1+d2,[PT[x] for x in g[::-1]]
# dokładna siatka: węzły co do metra, bez sklejania sąsiednich ulic; zgrubna wyżej zostaje na wypadek przerw w danych
GP=[];GN={};GA=C.defaultdict(dict);PRZ=np.array([st[i][1:3] for i in sorted(set(ID.values()))]);kp=cKDTree(PRZ)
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
gt=cKDTree(GP)
def dokl(a,b,mx):
    """najkrótsza droga w dokładnej siatce, nie dłuższa niż mx; None, gdy jej nie ma"""
    global PT,adj,kt
    z=PT,adj,kt;PT,adj,kt=GP,GA,gt
    try:w=way(a,b)
    finally:PT,adj,kt=z
    return w if w and w[0]<=mx else None
mm=lambda s:int(s[:2])*60+int(s[3:]);bit=lambda d:1<<d # dzień 0 = 29.12.2026
ALL=(1<<31)-1;NOT={'a':0,'b':bit(3),'c':bit(3),'d':bit(3),'n':bit(2)}  # 1.I i 31.XII; święta spoza rozkładu mapy pomijamy
runs=C.defaultdict(lambda:C.defaultdict(dict));used=set();v_=[]
ZLE={('Giżycko','<','Ruciane-Nida, dworzec')} # u przewoźnika 15:53, dwie minuty przed Piszem oddalonym o ponad 20 km: godziny nie podajemy
for kod,k,dni,l in T:
    for c_,ds in enumerate(dni):
        q=[]
        for r in l:
            v=r[1+c_]
            if v=='-' or (kod,k,r[0]) in ZLE:continue
            h=v.split('/');q.append((ID[r[0]]+FN,mm(h[0]),mm(h[-1])))
        m=ALL
        for x in ds:m&=~NOT[x]
        tm=[]
        for n in range(1,len(q)):tm+=[q[n][1]-q[n-1][2]]+([q[n][2]-q[n][1]] if n<len(q)-1 else [])
        assert min(tm)>=0;runs[tuple(x[0] for x in q)][tuple(tm)][q[0][2]]=m
        for a,b in zip(q,q[1:]):used.add((min(a[0],b[0]),max(a[0],b[0])));v_.append((a[0],b[0],b[1]-a[2],kod+k))
DOK=C.Counter();tr=Rj['tracks'];km=Rj['km'];XY=lambda j:st[j-FN][1:3];brak=[]
for a,b in sorted(used):
    k=f'{a},{b}'
    A0,B0=XY(a),XY(b);w=way(A0,B0) if k not in km else (km[k],None);l=math.dist(A0,B0);g=dokl(A0,B0,w[0]*(1.05 if k in km else 1.12)+.6 if w else 1.9*l+3);DOK[bool(g)]+=1
    if not g and k in km:continue
    if not g:print('  zgrubnie',st[a-FN][0],'→',st[b-FN][0],w and round(w[0],1))
    w=g or w
    if not w or w[0]>1.9*l+3:brak.append((st[a-FN][0],st[b-FN][0],round(l,1),w and round(w[0],1)))
    if not w:km[k]=round(l*1.25,1);continue
    if k not in km:km[k]=round(w[0],1)
    s=list(LineString([A0]+w[1]+[B0]).simplify(.012 if g else .035).coords)[1:-1];o=[];x,y=round(A0[0]*100),round(A0[1]*100)
    for u in s:
        i,j=round(u[0]*100,1),round(u[1]*100,1)
        if(i,j)!=(x,y):o+=[(lambda v:int(v) if v==int(v) else v)(round(v,1)) for v in(i-x,j-y)];x,y=i,j
    if o:tr[k]=o
print('dokładnie/zgrubnie',DOK);print('odcinki',len(used),'do sprawdzenia',brak)
for a,b,t,w in v_:
    f=km[f'{min(a,b)},{max(a,b)}']
    if t and f/t*60>85 or not t and f>1.2:print('  szybko',w,st[a-FN][0],'→',st[b-FN][0],f,'km',t,'min')
out=[]
for ids,pt in runs.items():
    n=round(sum(bin(m).count('1') for v in pt.values() for m in v.values())/31);out.append(['Polonus',n,list(ids),[[list(t),[x for s,m in sorted(v.items()) for x in(s,m)]] for t,v in pt.items()]])
dep=C.Counter()
for no,n,ids,pt in out:
    for j in ids:dep[j]+=sum(bin(v[1][i]).count('1') for v in pt for i in range(1,len(v[1]),2))
for i in pol:st[i][4]=round(dep[i+FN]/31,1)
# miasta, które miały własny znaczek z paczki, dostają go teraz ze wspólnego dworca
mi=json.loads(re.search(r'self\.MIASTA=(\[.*\]);?',ps)[1]);own={(h[n],h[n+1]):i for i,h in hub.items() for n in range(1,len(h),2)};left=[]
for x in mi:
    i=own.get((x[5],x[6]))
    if i is not None and int(i) in pol:lv[i]=[x[4],x[0]];print('miasto → wspólny dworzec',x[0])
    else:left.append(x)
MI={'Maków Mazowiecki, ul. Moniuszki','Przasnysz, dworzec autobusowy','Chorzele, plac Dworcowy','Wielbark, ul. Jagiełły','Dźwierzuty, ul. Sienkiewicza','Kadzidło, dworzec','Rozogi, Rynek','Serock, centrum','Wyszogród, ul. Mickiewicza','Kolno, dworzec autobusowy','Poddębice, ul. Łęczycka','Uniejów, ul. Kilińskiego','Grójec, al. Niepodległości','Białobrzegi, ul. Poświętna','Syców, ul. Kolejowa','Szczucin, Rynek','Stopnica, ul. Piotrowskiego','Rawa Mazowiecka, dworzec autobusowy'}
kolej=[s for s in json.load(open('../D2.json'))['stations'] if s[3]&1]
for i in pol:
    if str(i) in lv:continue
    big=st[i][0] in MI and not any(math.dist(s[1:3],st[i][1:3])<3 for s in kolej);lv[str(i)]=[3.2 if big else 9,st[i][0].split(',')[0] if big else st[i][0]]
F['pol']=pol;Rj['pol']=out
# ślepe odnogi: między dwoma przystankami autobus nie wjeżdża w ulicę, żeby wrócić tą samą drogą
import sys;sys.path.insert(0,'../../rev');from szpic import bez
bz=0
for kk,q in Rj['tracks'].items():
    a,b=map(int,kk.split(','))
    if a<FN or b<FN:continue
    a-=FN;b-=FN
    x,y=round(st[a][1]*100),round(st[a][2]*100);P=[(st[a][1],st[a][2])]
    for i in range(0,len(q),2):x+=q[i];y+=q[i+1];P.append((x/100,y/100))
    P.append((st[b][1],st[b][2]));Z,n=bez(P,.02,.045)
    if not n:continue
    bz+=n;x,y=round(st[a][1]*100),round(st[a][2]*100);o=[]
    for p in Z[1:-1]:
        dx,dy=round(p[0]*100-x,1),round(p[1]*100-y,1);x+=dx;y+=dy;o+=[int(dx) if dx==int(dx) else dx,int(dy) if dy==int(dy) else dy]
    Rj['tracks'][kk]=o
print('ślepe odnogi',bz)
J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
hd=lambda f:open(f).read().split('\n')[0]
open(A+'flix.js','w').write(hd('flix_przed.js')+'\n// oraz PKS Polonus (pol): rozkłady ze strony pkspolonus.pl, 30.12.2026; położenie przystanków: OpenStreetMap (ODbL)\nself.FLIX='+J(F)+';\n')
open(A+'flixrj.js','w').write(hd('flixrj_przed.js')+'\nself.FRJ='+J(Rj)+';\nif(self.onFlix)onFlix();\n')
open(A+'packs.js','w').write(re.sub(r'self\.MIASTA=\[.*\]',lambda _:'self.MIASTA='+J(left),ps))
print('relacje',len(out),'kursów na dobę',sum(o[1] for o in out),'miasta',len(mi),len(left))
