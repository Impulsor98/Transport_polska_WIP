# Kołobrzeg: tabele kierunków (odjazdy z pętli + minuty do przystanków) → kursy; położenie słupków z OpenStreetMap
import re,html,json,glob,math,collections as C,sys
from datetime import date,timedelta
from lancuch import gtfs
cl=lambda c:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',c))).strip()
SK=[('al.','aleja'),('św.',''),('św',''),('jedn.','jedności'),('jed.','jedności'),('j.','jedności'),('dyw.','dywizji'),('sienk.','sienkiewicza'),('kościół','kosciol'),('kosciół','kosciol'),('sw.','')]
STOP={'przy','p','ul','i','nr','oś','os','osiedle','pkp','o','1','2','01','02','03','04','05','06'}
OSM=json.load(open('osm_kg.json'))['kol']
def tok(n):
    n=re.sub(r'\bnr\.? ?\d+|\b\d nr\.? ?\d+|r\d+/\d','',n.lower().replace('ś','ś'));n=re.sub(r'(?<!6) \d$','',n)
    for a,b in SK:n=re.sub(r'(?<!\w)'+re.escape(a)+(r'(?!\w)' if a[-1]!='.' else ''),b+' ',n)
    n=n.replace('giełdowej','giełdowa').replace('żurawiej','żurawia').replace('wylotowej','wylotowa').replace('wschodniej','wschodnia').replace('koszalińskiej','koszalińska').replace('grudziądzkiej','grudziądzka').replace('słonecznej','słoneczna').replace('artyleryjskiej','artyleryjska').replace('granicznej','graniczna').replace('bema','bema').replace('różyckiego','różyckiego').replace('ośrodek','ośrodek')
    osi='osiedle' if re.search(r'osiedle|\bos\.|\boś\.',n) else ''
    rz=re.findall(r'\b(ii|i)\b',n);w={x for x in re.findall(r'\w+',n) if x not in STOP and x not in('i','ii')}
    return frozenset(w|({osi} if osi else set())|({'ii'} if 'ii' in rz else set()))
ALIAS={'Grzybowska - Warszawska':'Grzybowska przy Warszawskiej','Grzybowo - Nadmorska p. Wiejskiej':'Nadmorska przy Wiejskiej','Grzybowo - Nadmorska p. Sztormowe':'Grzybowo - Nadmorska przy Sztormowej','6 Dyw. Piechoty - Europejskie':'6 Dyw. Piechoty - os. Europejskie','Św. Wojciecha - Michałowskiego':'św. Wojciecha - kościół','Koszalińska / Grochowska':'Grochowska','Koszalińska - Grochowska':'Grochowska','Zdrojowa - Przyrodoleczniczy':'Zdrojowa - Zakład Przyrodoleczniczy I','Jagiellońska - dworzec PKP':'Jagiellońska - dworzec','Jagiellońska - Dworzec PKP':'Jagiellońska - dworzec','Jagiellońska - dworzec':'Jagiellońska - dworzec','Jagiellońska':'Jagiellońska - dworzec','Źródlana - dworzec PKP':'Źródlana Dworzec (01)','Źródlana - Dworzec PKP':'Źródlana Dworzec (01)','Arka':'Przesmyk','Mazowiecka przy Wesołej':'Mazowiecka przy Słonecznej','Mazowiecka p. Wesołej':'Mazowiecka przy Słonecznej','Mazowiecka I':'Mazowiecka przy Artyleryjskiej 1 Nr 06','Mazowiecka p. Artyleryjskiej':'Mazowiecka przy Artyleryjskiej 1 Nr 06','Starynowska - Kossaka':'Starynowska przy Kossaka','Łopuskiego':'Łopuskiego - Szpital 1 Nr 01','Armii Krajowej':'Armii Krajowej - Poczta 1 Nr 02','Bałtycka':'Bałtycka - Zarząd Portu','Koszalińska':'Koszalińska przy Wschodniej','Jedności Narodowej':'Jedności Narodowej przy Żurawiej','Mickiewicza':'Mickiewicza 1 kosciół Nr 02','Mazowiecka - ZAZ':'Mazowiecka ZAZ 1 Nr. 04','Mazowiecka ZAZ':'Mazowiecka ZAZ 1 Nr. 04','Kądzielno':'Kądzielno','Koszalińska - Kądzielno':'Kądzielno','Bolesława Chrobrego':'Budzistowo Chrobrego','Bałtycka - Port':'Bałtycka - Zarząd Portu','Podczele - ośrodek':'Podczele - ośrodek','Koszalińska - Podczele Ośrodek':'Podczele - ośrodek','Koszalińska - Podczele ośrodek':'Podczele - ośrodek','Koszalińska / Podczele ośrodek':'Podczele - ośrodek','Nowogródzka - Podczele':'Nowogródzka-Podczele nr. 01','Lwowska - Podczele':'Podczele - Lwowska','Tarnopolska - Podczele':'Podczele - Tarnopolska','Rościęcino I':'Rościęcino','Grzybowo - Pętla':'Grzybowo Pętla','Grzybowo - pętla':'Grzybowo Pętla','6 Dywizji Piechoty - oś. Europejskie':'6 Dyw. Piechoty - os. Europejskie','Wschodnia - WDW':'Wschodnia - WDW'}
TK={n:tok(n) for n in OSM if n!='?'}
def znajdz(n):
    n0=n
    if n in ALIAS:n=ALIAS[n]
    if n in OSM:return n,1
    t=tok(n);b=max(TK,key=lambda o:(len(t&TK[o])/max(1,len(t|TK[o])),-len(o)));return b,len(t&TK[b])/max(1,len(t|TK[b]))
L=[];W=C.OrderedDict()
for f in sorted(glob.glob('kol/*.html')):
    t=open(f).read();b=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);x=re.findall(r'<table.*?</table>',b,re.S)[0]
    R=[[cl(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)] for r in re.findall(r'<tr.*?</tr>',x,re.S)];n=R[0].index('Przystanki')
    G={int(r[0]):r[1:n] for r in R[1:] if r and r[0].isdigit()};P=[r[n:] for r in R[1:] if len(r)>n+1 and r[n] and r[n]!='Przystanki']
    L.append((f[4:-5],R[0][1:n],G,P));[W.setdefault(re.sub(r' ?\| ?',' - ',p[0])) for p in P]
if __name__=='__main__' and sys.argv[1:]==['nazwy']:
    for n in W:print(f'{n} → {znajdz(n)[0]} {znajdz(n)[1]:.2f}')

NAZ={'Mickiewicza 1 kosciół Nr 02':'Mickiewicza','Mazowiecka ZAZ 1 Nr. 04':'Mazowiecka - ZAZ','Zdrojowa - Zakład Przyrodoleczniczy I':'Zdrojowa - Przyrodoleczniczy','Źródlana Dworzec (01)':'Źródlana - dworzec PKP','Jagiellońska - dworzec':'Jagiellońska - dworzec PKP','Nowogródzka-Podczele nr. 01':'Podczele - Nowogródzka','Kądzielno':'Koszalińska - Kądzielno','Budzistowo Chrobrego':'Budzistowo - Chrobrego','Grzybowo Pętla':'Grzybowo - pętla','Nadmorska przy Wiejskiej':'Grzybowo - Nadmorska przy Wiejskiej','Starynowska I - piekarnia':'Starynowska - piekarnia','Trzebiatowska - rynek':'Trzebiatowska - Rynek'}
def ladna(o):
    if o in NAZ:return NAZ[o]
    n=re.sub(r'\s*\d? ?N[Rr]\.? ?\d+$| \d$','',o).replace('6 Dyw. Piechoty','6. Dywizji Piechoty').replace('6 Dywizji','6. Dywizji').replace('Aleja św.','Al. św.').replace('Aleja Św.','Al. św.');return n[0].upper()+n[1:]
XY=lambda p:(p[0]*68.54,-p[1]*111.32);D=math.dist
def slupki(N):
    """N: nazwy przystanków jednego kierunku → [(id, nazwa, lat, lon)]: ze słupków tej samej nazwy ten po prawej stronie jazdy, blisko trasy"""
    K=[]
    for n in N:
        o,w=znajdz(n)
        K.append((ladna(o),[tuple(v[:2]) for m in ([o] if o in NAZ or 'worzec' in o else [m for m in OSM if TK.get(m)==TK[o]]) for v in OSM[m]]) if w>=.99 else (n[0].upper()+n[1:],None))
    M=[(sum(x for x,_ in c)/len(c),sum(y for _,y in c)/len(c)) if c else None for _,c in K]
    for i,m in enumerate(M):
        if m is None:
            a=next((j for j in range(i-1,-1,-1) if K[j][1]),None);b=next((j for j in range(i+1,len(K)) if K[j][1]),None);a=b if a is None else a;b=a if b is None else b;f=(i-a)/(b-a) if b!=a else 0
            M[i]=tuple(M[a][z]*(1-f)+M[b][z]*f for z in(0,1))
    o=[]
    for i,(n,c) in enumerate(K):
        p=M[i]
        if c and len(c)>1:
            a,b=XY(M[max(0,i-1)]),XY(M[min(len(M)-1,i+1)]);ob=lambda q:D(a,XY(q))+D(XY(q),b);m0=min(map(ob,c));c=[q for q in c if ob(q)<m0+.12];d=(b[0]-a[0],b[1]-a[1]);p=max(c,key=lambda q:-d[1]*(XY(q)[0]-a[0])+d[0]*(XY(q)[1]-a[1]))
        i_=f'{n}@{p[0]:.4f},{p[1]:.4f}';ST[i_]=(n,round(p[1],5),round(p[0],5));o.append(i_)
    return o
ST={};R=[];num=lambda v:int(float(v.replace(',','.')))
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SY=date(2026,12,31);NR=date(2027,1,1);TK3=date(2027,1,6)
SV={'P':[d for d in DNI if d.weekday()<5 and d not in(SY,NR,TK3)],'S':[d for d in DNI if d.weekday()==5],'N':[d for d in DNI if d.weekday()==6 or d==TK3],'Y':[SY],'R':[NR],'U':[d for d in DNI if d.weekday()<5 and d not in(SY,NR,TK3) and d>=date(2027,1,4)]}
KOL={'Dzień powszedni':'P','Roboczy':'P','Sobota':'S','Niedziela':'N','Nowy Rok':'R','Wigilia / Sylwester':'Y'}
if __name__=='__main__' and not sys.argv[1:]:
    for f,H,G,P in L:
        if 'szczecinska' in f:continue # ta sama jazda co 1-zieleniewo-jagiellonska, z tabliczki sąsiedniego przystanku
        P=[(re.sub(r' ?\| ?',' - ',p[0]),p[1:]) for p in P];l={'linia':'S','s':'S','bis':'BIS'}.get(f.split('-')[0],f.split('-')[0].upper())
        if f=='4-arka-starynowska':P[-1:]=[('Starynowska - pętla',['25']),('Korzystno I',['27']),('Korzystno II',['28']),('Korzystno - pętla',['29'])]
        S=slupki([p[0] for p in P]);nm=[p[0] for p in P];iz=lambda x:next(i for i,n in enumerate(nm) if n.lower().startswith(x))
        for c,h in enumerate(H):
            if h not in KOL:continue
            for g,w in G.items():
                for z in re.findall(r'(\d\d)([a-z#+]?)',w[c].lower()):
                    t=g*60+int(z[0]);x=z[1];sv=KOL[h];e=len(P);k=0
                    if x=='#':continue
                    if x=='s':sv='U'
                    if f=='1-jagiellonska-zieleniewo':e=len(P) if x=='v' else iz('6. dywizji piechoty - cmentarz')+1 if x=='c' else iz('zieleniewo - pętla')+1
                    if f=='1-zieleniewo-jagiellonska':k=int(x=='y')
                    if f=='4-arka-starynowska':e=iz('korzystno - ')+1 if x=='v' else iz('starynowska - pętla')+1
                    if f=='5-podczele-grzybowska' and x=='+':e=iz('jagiello')+1
                    if f[0]=='7':k=int(x!='+')
                    q=[(S[i],t+num(p[1][k])) for i,p in enumerate(P[:e]) if len(p[1])>k and re.match(r'[\d.,]+$',p[1][k])]
                    if f=='4-arka-starynowska' and x=='v':q=[a for a,p in zip(q,P) if p[0]!='Starynowska - pętla']
                    assert len(q)>3 and all(a[1]<=b[1] for a,b in zip(q,q[1:])),(f,q);R.append((l,sv,q))
                    if h=='Niedziela' and t<=18*60 and 'Wigilia / Sylwester' not in H:R.append((l,'Y',q))
    gtfs('../pks/z/kolobrzeg.zip','Komunikacja Miejska w Kołobrzegu','https://km.kolobrzeg.pl',R,ST,SV)
    print(len(R),C.Counter(r[1] for r in R),C.Counter(r[0] for r in R),len(ST));v=C.Counter()
    for *_,q in R:
        for a,b in zip(q,q[1:]):d=D(XY(ST[a[0]][:0:-1]),XY(ST[b[0]][:0:-1]));v[round(d,1),ST[a[0]][0],ST[b[0]][0],b[1]-a[1]]+=1
    print(sorted(v,reverse=True)[:14])
