# Grudziądz: rozklad.json (z PDF-ów) + położenia z OSM → GTFS
import json,re,unicodedata,math,pickle,heapq,csv,io,zipfile,collections as C
from datetime import date,timedelta
S='/sciezka/robocza/';KX=111.32*math.cos(math.radians(52));xy=lambda a,b:((a-19.3)*KX,-(b-52)*111.32);ll=lambda p:(p[0]/KX+19.3,52-p[1]/111.32);D=math.dist
d=json.load(open(S+'gru/rozklad.json'));U=json.load(open(S+'gru/ulice.json'))
NAZ={'Włodka /':'Włodka','Miłoleśna Konstytucji / 3 Południowa Maja / COZ':'Konstytucji 3 Maja / COZ','Szosa Chełmińska Toruńska / Tytoniowa / Magazynowa':'Chełmińska / Tytoniowa','Galeria / Grudziądzka':'Galeria Grudziądzka','Galeria Grudziądka':'Galeria Grudziądzka','Kalnikowa':'Kalinkowa','Droga Graniczna /Rondo Grabskiego':'Droga Graniczna / Rondo Grabskiego','Hallera - Dworcowa':'Hallera / Dworcowa','Ikara / Skarżynskiego':'Ikara / Skarżyńskiego','Polskich / Skrzydeł':'Polskich Skrzydeł','Konarskiego Szkoła':'Konarskiego / Szkoła','Wybickiego/ Solna':'Wybickiego / Solna','RZĄDZ':'Rządz','TARPNO':'Tarpno','Tarpno (pętla)':'Tarpno','AL. 23 STYCZNIA':'al. 23 Stycznia','Lotnicza / Rondo Andersa':'Lotnicza / Rondo gen. Andersa','Hallera / Bora - Komorowskiego':'Hallera / Bora Komorowskiego','Kalinkowa / Skwer handlowy':'Kalinkowa / Skwer Handlowy'}
F=lambda s:re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)|\bnz\b|\baleja\b|\bal\b|petla|koncowy|tymczasowy','',unicodedata.normalize('NFD',s.lower().replace('ł','l')).encode('ascii','ignore').decode()))
INNE={'Jaskółcza':'Jaskółcza/Kobylanka','Lotnicza / Rondo gen. Andersa':'Lotnicza/Rondo Andersa','Müller / Fabryka Świec':'Biały Bór/Fabryka świec','Rondo gen. Maczka':'Rondo Maczka','Rydygiera / Przychodnie':'Rydygiera/Przychodnia','Waryńskiego / Mierosławskiego':'Waryńskiego/Mierowsławskiego','Szosa Toruńska / Przejazd':'Mniszek/Przejazd','Dworcowa / Hallera':'Hallera/Dworcowa','Rogóźno / Dworzec Kolejowy':'Rogóźno Pomorskie'}
O=C.defaultdict(list);OS=C.defaultdict(list)
for c,n,x,y,t in json.load(open(S+'gru/bs.json')):
    if n and c in('platform','bus_stop','stop_position'):
        p=xy(x,y)
        if n=='Mniszek' and x<18.7:continue
        (OS if c=='stop_position' else O)[F(n)].append(p)
sr=lambda L:(sum(p[0] for p in L)/len(L),sum(p[1] for p in L)/len(L))
RO={n:xy(*sr([p for s in U[u] for p in s])) for n,u in{'Rondo Lotników':'Rondo Lotników','Droga Graniczna / Rondo Grabskiego':'Rondo Władysława Grabskiego'}.items()}
WS={}
try:WS=json.load(open(S+'gru/wsie.json'))
except OSError:pass
RO.update({n:xy(*p) for n,p in WS.items()})
def kand(n):
    if n in RO:return[(RO[n],0)]
    k=F(INNE.get(n,n));P=[];s=OS.get(k,[])
    for p in O.get(k,[]):
        if all(D(p,q[0])>.012 for q in P):P.append((p,min(s,key=lambda q:D(p,q)) if s and min(D(p,q) for q in s)<.04 else 0))
    for q in s: # przystanek znany tylko z jezdni
        if all(D(q,p[0])>.05 for p in P):P.append((q,0))
    return P
# najkrótsza droga ulicami, do położeń przystanków, których nie ma w OSM
G=C.defaultdict(list);kk=lambda p:(round(p[0],3),round(p[1],3))
for c,l in pickle.load(open(S+'pks/osm/grudziadz.pkl','rb')):
    if c=='service':continue
    for a,b in zip(l,l[1:]):a,b=kk(a),kk(b);G[a].append((b,D(a,b)));G[b].append((a,D(a,b)))
ND=list(G)
def droga(p,q):
    a=min(ND,key=lambda n:D(n,p));b=min(ND,key=lambda n:D(n,q));ds={a:0};pr={};h=[(0,a)]
    while h:
        x,n=heapq.heappop(h)
        if n==b:break
        if x>ds[n]:continue
        for m,w in G[n]:
            if x+w<ds.get(m,1e9):ds[m]=x+w;pr[m]=n;heapq.heappush(h,(x+w,m))
    r=[b]
    while r[-1]!=a:r.append(pr[r[-1]])
    return r[::-1]
def punkt(r,f):
    L=[0]
    for a,b in zip(r,r[1:]):L.append(L[-1]+D(a,b))
    z=f*L[-1]
    for i in range(1,len(r)):
        if L[i]>=z:u=(z-L[i-1])/((L[i]-L[i-1]) or 1);return(r[i-1][0]+(r[i][0]-r[i-1][0])*u,r[i-1][1]+(r[i][1]-r[i-1][1])*u)
    return r[-1]
IDS={};WST=C.defaultdict(list)
def id_(n,p):
    k=(n,round(p[0],3),round(p[1],3))
    if k not in IDS:
        for (m,x,y),i in IDS.items():
            if m==n and D((x,y),p)<.04:return i
        IDS[k]=len(IDS)+1
    return IDS[k]
NOWE={}
def dobierz(T): # T=[(nazwa,minuta)] → numery słupków: najkrótsza trasa, słupek po prawej stronie jazdy
    K=[kand(n) for n,_ in T];z=[i for i in range(len(T)) if K[i]]
    P=[None]*len(T);c0=sr([K[i][0][0] for i in z]);best=[{j:(0,None) for j in range(len(K[z[0]]))}]
    for a,b in zip(z,z[1:]):
        o={}
        for j,(q,sq) in enumerate(K[b]):
            m=None
            for i,(p,sp) in enumerate(K[a]):
                dx,dy=q[0]-p[0],q[1]-p[1];l=math.hypot(dx,dy);kara=0
                for u,s in((p,sp),(q,sq)):
                    if s and l>.03 and (dx*(u[1]-s[1])-dy*(u[0]-s[0]))/l<-.002:kara+=.25 # y rośnie na południe: dodatni iloczyn = prawa strona
                v=best[-1][i][0]+l+kara
                if m is None or v<m[0]:m=(v,i)
            o[j]=m
        best.append(o)
    j=min(best[-1],key=lambda j:best[-1][j][0])
    for n in range(len(z)-1,-1,-1):P[z[n]]=K[z[n]][j][0];j=best[n][j][1]
    for i in range(len(T)):
        if P[i] is None:
            a=max((x for x in z if x<i),default=None);b=min((x for x in z if x>i),default=None);assert a is not None and b is not None,(T[i],T)
            P[i]=NOWE.setdefault(T[i][0],punkt(droga(P[a],P[b]),(T[i][1]-T[a][1])/((T[b][1]-T[a][1]) or 1)));WST[T[i][0]].append(P[i])
    return[id_(n,p) for (n,_),p in zip(T,P)]
SKR={('19',0,'X'):('','Szosa Toruńska / Magazynowa',None),('22',0,'X'):('','Szosa Toruńska / Magazynowa',None),('22',0,'Y'):('','Szosa Toruńska / Magazynowa','al. 23 Stycznia'),('13',0,'C'):('',None,'Warszawska / Rydygiera'),('21',1,'D'):('B',None,None)}
OST={ # Sylwester: ostatnie kursy z komunikatu (pierwsza stacja linii → minuta)
'2':{'Rządz':1160,'Tarpno':1151,'Dworzec Kolejowy':1439},'3':{'Rydygiera / Szpital':1113,'Rogóźno / Urząd Gminy':1185,'Dębowa':1185,'Dębowa / Dworzec':1185},'4':{'Rządz':1092,'Lipowa / Szkoła':1151},'7':{'Rogóźno / Urząd Gminy':1067},'8':{'Rydygiera / Szpital':1112,'Rondo gen. Maczka':1166,'al. 23 Stycznia':1112},'10':{'Tarpno':782,'Müller / Fabryka Świec':855},'11':{'al. 23 Stycznia':1050,'Rządz':1103},'12':{'Strzemięcin':1140,'Poniatowskiego':1180},'13':{'18 Pułku Ułanów Pomorskich':960,'al. 23 Stycznia':960,'Jaskółcza':1017},'14':{'Rządz':993,'Budowlanych':1027},'15':{'Lotnicza / Rondo gen. Andersa':908,'Lipowa / Szkoła':962},'16':{'Mniszek':995,'Tarpno':1047},'17':{'Mniszek':944,'Jaskółcza':995},'18':{'Rydygiera / Szpital':1100,'Poniatowskiego':1148},'19':{'Mniszek':1120,'al. 23 Stycznia':1138,'Poniatowskiego':1138,'Szosa Toruńska / Magazynowa':1120},'21':{'Mniszek':1082,'Rydygiera / Szpital':1154},'22':{'Mniszek':1091,'Poniatowskiego':1165,'al. 23 Stycznia':1165,'Szosa Toruńska / Magazynowa':1091}}
R=[];brak=C.Counter();PAM={};nied=C.Counter()
for l,v in d.items():
    lin='2' if l=='T2' else str(int(l)) if l.isdigit() else l
    for i,t in enumerate(v):
        for dn,h,m,lit in t['odj']:
            a=b=None;kol=lit
            if (l,i,lit) in SKR:kol,a,b=SKR[l,i,lit]
            if kol not in t['kol']:brak[l,i,lit]+=1;continue
            j=t['kol'].index(kol);T=[(NAZ.get(n,n),c[j]) for n,c in t['trasa'] if c[j] is not None];nz=[n for n,_ in T]
            if a:T=T[nz.index(a):]
            if b:T=T[:[n for n,_ in T].index(b)+1]
            k=tuple(T)
            if k not in PAM:PAM[k]=dobierz(T)
            t0=h*60+m+(1440 if h<4 and l=='N' else 0)-T[0][1]
            z=[]
            for (n,c),s in zip(T,PAM[k]):
                if z and z[-1][1]==s:continue
                z.append((t0+c,s))
            R.append((lin,'NZ' if lin=='N' and dn=='SN' else dn,z,T[0][0]))
            if lin in OST and T[0][0] not in OST[lin]:nied[lin,T[0][0]]+=1
print('pominięte',dict(brak),'bez godziny w Sylwestra',dict(nied));print('wstawione wg czasu',{n:[tuple(round(x,4) for x in ll(p)) for p in P[:2]] for n,P in WST.items()})
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SY=date(2026,12,31)
def typ(x):return 'N' if x.weekday()==6 or x in(date(2027,1,1),date(2027,1,6)) else 'S' if x.weekday()==5 else 'W'
TRIP=[]
for l,dn,z,p in R:
    dn=dn.replace('NZ','SN')
    TRIP.append((l,dn,z))
    if 'W' in dn and l!='N' and z[0][0]<=OST[l].get(p,min(OST[l].values())):TRIP.append((l,'Y',z))
    if l=='N' and 'W' in dn and z[0][0]%1440<300:TRIP.append((l,'Y',z))
DNX=sorted({t[1] for t in TRIP});print(DNX,len(TRIP),len(IDS))
if __name__=='__main__':
    z=zipfile.ZipFile(S+'pks/z/grudziadz.zip','w',zipfile.ZIP_DEFLATED)
    def zap(f,h,w): b=io.StringIO();c=csv.writer(b);c.writerow(h);c.writerows(w);z.writestr(f,b.getvalue())
    H=lambda t:f'{t//60:02}:{t%60:02}:00';TT=[t for t in TRIP if t[0]!='2'];uz={s for t in TT for _,s in t[2]}
    zap('agency.txt',['agency_id','agency_name','agency_url','agency_timezone'],[['1','MZK Grudziądz','https://transport.grudziadz.pl','Europe/Warsaw']])
    zap('routes.txt',['route_id','agency_id','route_short_name','route_long_name','route_type'],[[l,'1',l,'','3'] for l in sorted({t[0] for t in TT})])
    zap('calendar_dates.txt',['service_id','date','exception_type'],[[s,f'{x:%Y%m%d}',1] for s in DNX for x in DNI if (s=='Y' if x==SY else s!='Y' and typ(x) in s)])
    zap('stops.txt',['stop_id','stop_name','stop_lat','stop_lon'],[[i,n,round(ll((x,y))[1],6),round(ll((x,y))[0],6)] for (n,x,y),i in IDS.items() if i in uz])
    zap('trips.txt',['route_id','service_id','trip_id'],[[l,s,i] for i,(l,s,_) in enumerate(TT)])
    zap('stop_times.txt',['trip_id','arrival_time','departure_time','stop_id','stop_sequence'],[[i,H(t),H(t),s,j] for i,(_,_,q) in enumerate(TT) for j,(t,s) in enumerate(q)]);z.close();print('zapisane',len(TT),len(uz))
