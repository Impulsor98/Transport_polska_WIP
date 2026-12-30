import json,re,unicodedata,math,pickle,collections as C,datetime as D,openpyxl
def nn(s):
    s=s.lower().replace('ł','l'); s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'\(.*?\)','',s);s=re.sub(r' (SKM|P2)$','',s,flags=re.I); s=re.sub(r'\b(stacja|przystanek|osobowa|osobowy|pkp|st)\b','',s); return re.sub(r'[^a-z0-9]','',s)
KX=111.32*math.cos(math.radians(52))
def xy(lon,lat): return ((lon-19.3)*KX,(lat-52)*111.32)
OS_FIX={'kruszwica':(18.33,52.68),'polaniecpolnocny':(21.30,50.443),'polaniec':(21.277,50.433),'portlotniczyszczecingoleniow':(14.905,53.593)}
def dist(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])
rows=json.load(open('pts.json')); O=json.load(open('osm.json'))
OS={k:[(xy(o[0],o[1]),o[2],o[3]) for o in v] for k,v in O.items()}
for k_,v_ in OS_FIX.items(): OS.setdefault(k_,[(xy(*v_),'ok',k_)])
STOP={'PO','ST','LPO','MPO','POGP','PODS','PGLP','PBSP','MLP','POGT'}
TODAY=D.date(2026,12,29)
# ---- zamknięcia z załącznika 5.3
def dt(s): d,m,y=s.split('.');return D.date(int(y),int(m),int(d))
def now(txt):
    if not txt: return None
    t=str(txt).replace('\n',' ')
    if 'cały rozkład' in t: return 'cały rozkład jazdy 2026/2027'
    for a,b in re.findall(r'(\d\d\.\d\d\.\d{4})\s*(?:-|–|do)\s*(\d\d\.\d\d\.\d{4})',t):
        if dt(a)<=TODAY<=dt(b): return 'do '+b
    t2=re.sub(r'(\d\d\.\d\d\.\d{4})\s*(?:-|–|do)\s*(\d\d\.\d\d\.\d{4})','',t)
    for b in re.findall(r'do\s+(\d\d\.\d\d\.\d{4})',t2):
        if TODAY<=dt(b): return 'do '+b
    for a in re.findall(r'od\s+(\d\d\.\d\d\.\d{4})',t2):
        if dt(a)<=TODAY: return 'od '+a
    return None
W=C.defaultdict(list)
w=openpyxl.load_workbook('plk/Zal_5.3_Reg26_27_v21_POL-ANG_IV_korekta.xlsx',read_only=True)
for i,r in enumerate(w.worksheets[0].iter_rows(values_only=True)):
    if i<=6 or not r[1] or not r[2]: continue
    n=str(r[1]).strip(); sec=str(r[2]).replace('\n',' ').strip()
    if 'stacja' in sec.lower() or ' - ' not in sec: continue
    full,lim=now(r[3]),now(r[4])
    if n in('1','138') and full: lim,full=full,None      # pociągi jadą równoległymi torami
    if full or lim: W[n].append((sec,'X' if full else 'L',full or lim))
OFF=C.defaultdict(list)
for r in openpyxl.load_workbook('plk/ZAL_1_26-27_v29_POL-ANG_publ.xlsx',read_only=True).worksheets[1].iter_rows(values_only=True):
    if r[6] and r[0]:
        for a,b in re.findall(r'od km (-?\d+,\d+) do km (\d+,\d+)',str(r[6])): OFF[str(r[0]).strip()].append((float(a.replace(',','.')),float(b.replace(',','.'))))
# ---- punkty linii
L=C.OrderedDict()
for r in rows:
    if r[7]=='ZAGR': continue
    L.setdefault(r[0],dict(name=r[1],pts=[]))['pts'].append(dict(t=r[2],n=r[3],km=r[4],p=r[5],req=r[6],m=r[7]))
SKIP=set('13 20x 57 59 60 63 92 116 126 141 145 152 153 154 161 164 167 171 176 180 183 189 200 217 226 228 237 240 243 246 394 395 430 509 776 24 66x 67x 76x 83 114 295 296 349 24 82 238'.split())
FORCE={'12':[('Skierniewice','Łuków','u')],'14':[('Głogów','Żagań','u')],'31':[],'34':[('Ostrołęka','Małkinia','u')],
'36':[('Śniadowo - Stara Stacja','Sokoły','u')],'39':[],'132':[('Bytom','Pyskowice','u')],
'149':[('Zabrze Makoszowy','Przyszowice','u')],'175':[('Strzelce Opolskie','Kluczbork','u')],
'103':[('Trzebinia','Wadowice','u')],'181':[('Kępno','Oleśnica','u')],'190':[('Bielsko-Biała Główna','Skoczów','u')],
'201':[('Nowa Wieś Wielka','Bydgoszcz Wschód','u')],'208':[('Działdowo','Brodnica','u')],'209':[('Kowalewo Pomorskie','Chełmża','u')],
'212':[('Lipusz','Korzybie','u')],'218':[],'223':[('Czerwonka','Ełk','u')],'225':[('Nidzica','Wielbark','u')],
'229':[('Pruszcz Gdański','Stara Piła','u'),('Kartuzy','Lębork','u')],'230':[('Wejherowo','Garczegorze','u')],'236':[('Wągrowiec','Bzowo Goraj','u')],
'254':[('Tropy','Braniewo','u')],'256':[('Szymankowo','Nowy Dwór Gdański','u')],'281':[('Gniezno Winiary','Kcynia','u'),('Nakło nad Notecią','Chojnice','u')],
'283':[('Jelenia Góra','Żagań','u')],'302':[('Malczyce','Strzegom','u')],'356':[('Kcynia','Bydgoszcz Główna','u')],'360':[('Jarocin','Kąkolewo','u')],
'362':[('Kobylin','Rawicz','u')],'363':[('Międzychód','Skwierzyna','u')],'364':[('Międzyrzecz','Rzepin','u')],'375':[('Międzyrzecz','Toporów','u')],'377':[('Gniezno Winiary','Sława Wielkopolska','u')],
'410':[('Złocieniec','Choszczno','u')],'301':[('Jełowa','Namysłów','u')],'179':[('Tychy Grota Roweckiego','Mysłowice Kosztowy','x')],'115':[],'41':[('Olecko','Gołdap','u')],'66':[],
'275':[('Bieniów','Gubinek','u')]}
BORDER={'2','3','6','14','51','91','93','101x','107','139','276','278','299','311','358','408','409','84'}
nodes=[];byname=C.defaultdict(list)
def node(name,p,exact=True):
    k=nn(name)
    for i in byname[k]:
        d_=dist(nodes[i]['p'],p);q_=lambda t:bool(re.search('przystanek|osobowa',t.lower()))
        if d_<2.5 and not(d_>.3 and q_(nodes[i]['n'])!=q_(name)): return i   # „X” i „X Przystanek” to dwie stacje
    nodes.append(dict(n=name,p=p,a=0,f=0,h=not exact));byname[k].append(len(nodes)-1);return len(nodes)-1
segs=[] # (linia, status, nota, [węzły])
log=[]
def locate(P):
    cand=[]
    for q in P:
        c=OS.get(nn(q['n']),[])
        cand.append([(o[0],o[1]) for o in c] or [(nodes[i]['p'],'ok') for i in byname[nn(q['n'])]])
    idx=[i for i,c in enumerate(cand) if c]
    if not idx: return [None]*len(P)
    # Viterbi z możliwością odrzucenia punktu
    best={}
    for a,i in enumerate(idx):
        for j,(p,_) in enumerate(cand[i]):
            b=(8*a,None)
            for ii in idx[max(0,a-8):a]:
                dk=abs(P[i]['km']-P[ii]['km'])
                for jj,(pp,_) in enumerate(cand[ii]):
                    d=dist(p,pp)
                    if d>dk*1.12+2.5: continue
                    c=best[ii,jj][0]+max(0,dk-d)*.03+max(0,d-dk)*1+8*(idx.index(i)-idx.index(ii)-1)
                    if c<b[0]: b=(c,(ii,jj))
            best[i,j]=b
    e=min(best,key=lambda k:best[k][0]+8*(len(idx)-1-idx.index(k[0])))
    pos=[None]*len(P)
    while e: pos[e[0]]=cand[e[0]][e[1]][0]; e=best[e][1]
    return pos
def sname(pts,name):
    k=nn(name)
    for i,q in enumerate(pts):
        if nn(q['n'])==k: return i
    for i,q in enumerate(pts):
        if nn(q['n']).startswith(k) or k.startswith(nn(q['n'])): return i
    return None
for n,l in L.items():
    if n in SKIP: continue
    P=sorted(l['pts'],key=lambda q:q['km'])
    for q in P:
        os_=OS.get(nn(q['n']),[])
        q['act']=bool(q['p']) or (q['m'] in('KRAJ','KRAJ/PLK') and q['t'] in STOP and any(o[1]=='ok' for o in os_) and n not in('254','208'))
        if n=='250' and q['t'] in STOP: q['act']=True
        q['old']=not q['act'] and q['t'] in STOP
    if sum(q['act'] for q in P)<1 and sum(q['old'] for q in P)<3: continue
    if int(re.sub(r'\D','',n))>=440 and sum(q['act'] or q['old'] for q in P)<2: continue
    if sum(q['act'] or q['old'] for q in P)<2: continue
    pos=locate(P)
    keep=[i for i,q in enumerate(P) if q['act'] or q['old'] or (q['t']=='PGR' and n in BORDER)]
    loc=[i for i in range(len(P)) if pos[i]]
    if len(loc)<2: log.append(('brak poz',n,l['name']));continue
    for i in keep:
        if pos[i]: continue
        a=[j for j in loc if j<i];b=[j for j in loc if j>i]
        if a and b:
            a,b=a[-1],b[0];t=(P[i]['km']-P[a]['km'])/max(.01,P[b]['km']-P[a]['km'])
            pos[i]=tuple(pos[a][k]+t*(pos[b][k]-pos[a][k]) for k in(0,1));P[i]['h']=1
        elif P[i]['t']=='PGR':
            a=a[-2:]
            if len(a)==2 and P[i]['km']-P[a[1]]['km']<16:
                u=[pos[a[1]][k]-pos[a[0]][k] for k in(0,1)];s=(P[i]['km']-P[a[1]]['km'])*.85/max(.1,math.hypot(*u));pos[i]=tuple(pos[a[1]][k]+u[k]*s for k in(0,1));P[i]['h']=1
        elif P[i]['act']: log.append(('koniec bez pozycji',n,P[i]['n']))
    keep=[i for i in keep if pos[i]]
    Q=[P[i] for i in keep]; ids=[node(P[i]['n'],pos[i],not P[i].get('h')) for i in keep]
    for q,i in zip(Q,ids):
        if q['act']: nodes[i]['a']=1
        if q['t']=='PGR': nodes[i]['b']=1
        if q['req']: nodes[i]['req']=1
    st=[]
    f=FORCE.get(n)
    if f is None:
        for i in range(len(Q)-1): st.append(None)
    st=['a']*(len(Q)-1)
    actidx=[i for i,q in enumerate(Q) if q['act']]
    for i in range(len(Q)-1):
        if not actidx or i<actidx[0] or i>=actidx[-1]: st[i]='u'
        if Q[i+1]['t']=='PGR' and Q[i]['act']: st[i]='a'
    note=['']*len(st)
    def rng(a,b):
        a={'Somonio':'Somonino','podg. Brynów':'Katowice'}.get(a,a);b={'podg. Brynów':'Katowice Ligota','Chybie':'Chybie'}.get(b,b)
        if n=='139' and b=='Katowice Ligota': a='Katowice'
        i,j=sname(P,a),sname(P,b)
        if i is None or j is None: return None
        lo,hi=sorted((P[i]['km'],P[j]['km']))
        return [e for e in range(len(Q)-1) if min(hi,Q[e+1]['km'])-max(lo,Q[e]['km'])>.5*(Q[e+1]['km']-Q[e]['km'])]
    for a,b,s in f or []:
        r=rng(a,b)
        if r is None: log.append(('FORCE?',n,a,b));continue
        for i in r: st[i]=s
    for sec,k,til in W.get(n,[]):
        ps=[x.strip() for x in re.split(r'\s+-\s+',sec)]
        r=rng(ps[0],ps[-1]) 
        if not r: log.append(('5.3?',n,sec,k));continue
        for i in r:
            if k=='X' : st[i]='r';note[i]='Ruch pociągów wstrzymany '+('przez ' if til[0]=='c' else '')+til
            elif st[i]=='a': st[i]='r';note[i]='Pociągi kursują jednym torem, prace '+('przez ' if til[0]=='c' else '')+til
    if n=='406':
        for i in rng('Szczecin Główny','Police'): st[i]='r';note[i]='Bez pociągów pasażerskich; start SKM Szczecin zapowiadany na marzec 2027'
    if n=='212':
        for i in rng('Lipusz','Bytów') or []: st[i]='r';note[i]='Remont, powrót pociągów planowany na wrzesień 2027'
    if n=='322':
        for i in range(len(st)):
            if st[i]=='u': st[i]='b';note[i]='Odbudowa linii'
    if n=='284':pass
    for e in range(len(st)):
        if st[e]=='u': note[e]='Linia wyłączona z użytku przez PLK' if any(min(h,Q[e+1]['km'])-max(l_,Q[e]['km'])>.5*(Q[e+1]['km']-Q[e]['km']) for l_,h in OFF.get(n,[])) else 'Bez pociągów pasażerskich; tor istnieje, możliwy ruch towarowy'
    i=0
    while i<len(st):
        j=i
        while j+1<len(st) and (st[j+1],note[j+1])==(st[i],note[i]): j+=1
        if st[i]!='x': segs.append((n,st[i],note[i],ids[i:j+2]))
        i=j+1
    l['ok']=1
names={n:l['name'] for n,l in L.items()}
# ---- linie spoza wykazu PLK
def add(num,name,st,note,stops,act=None):
    names[num]=name;ids=[]
    prev=None
    for s in stops:
        if isinstance(s,tuple): i=node(s[0],xy(s[1],s[2]))
        else:
            c=OS.get(nn(s),[])
            ex=byname[nn(s)]
            pts=[o[0] for o in c]+[nodes[i]['p'] for i in ex]
            if not pts: log.append(('add?',num,s));continue
            p=min(pts,key=lambda p:dist(p,prev)) if prev else pts[0]
            i=node(s,p)
        prev=nodes[i]['p'];ids.append(i)
        if st=='a': nodes[i]['a']=1
    segs.append((num,st,note,ids))
add('WKD','Warszawska Kolej Dojazdowa','a','',['Warszawa Śródmieście WKD','Warszawa Ochota WKD','Warszawa Zachodnia WKD','Warszawa Reduta Ordona','Warszawa Aleje Jerozolimskie','Warszawa Raków','Warszawa Salomea','Opacz','Michałowice','Reguły','Malichy','Tworki','Pruszków WKD','Komorów','Nowa Wieś Warszawska','Kanie Helenowskie','Otrębusy','Podkowa Leśna Wschodnia','Podkowa Leśna Główna','Podkowa Leśna Zachodnia','Kazimierówka','Brzózki','Grodzisk Mazowiecki Okrężna','Grodzisk Mazowiecki Piaskowa','Grodzisk Mazowiecki Jordanowice','Grodzisk Mazowiecki Radońska'])
add('WKD','Warszawska Kolej Dojazdowa','a','',['Podkowa Leśna Zachodnia','Polesie','Milanówek Grudów'])
add('310','KOBIERZYCE - PIŁAWA GÓRNA','r','Odbudowa odcinka Kobierzyce - Łagiewniki',[('Kobierzyce',16.92597,50.97349),'Jordanów Śląski',('Łagiewniki',16.84986,50.79003)])
add('310','KOBIERZYCE - PIŁAWA GÓRNA','a','',[('Łagiewniki',16.84986,50.79003),('Niemcza',16.83721,50.71498),'Piława Górna'])
add('319','ŁAGIEWNIKI - STRZELIN','u','Odbudowana w 2026 r., bez potwierdzonego rozkładu pociągów pasażerskich',[('Łagiewniki',16.84986,50.79003),'Strzelin'])
add('303','ROKITKI - PRZEMKÓW','b','Odbudowa linii',['Chocianów','Przemków Odlewnia'])
add('318','SREBRNA GÓRA - BIELAWA ZACHODNIA','b','Odbudowa linii',[('Bielawa Góry Sowie',*next((o[0],o[1]) for o in O[nn('Bielawa Góry Sowie')])),'Ostroszowice','Grodziszcze','Jemna','Srebrna Góra'])
add('550','ŁÓDŹ FABRYCZNA - ŁÓDŹ KALISKA (tunel)','b','Tunel średnicowy w budowie; drążenie wstrzymane do wyboru nowego wykonawcy',['Łódź Fabryczna','Łódź Śródmieście',('Łódź Polesie',19.44,51.777),'Łódź Kaliska'])
add('552','ŁÓDŹ POLESIE - ŁÓDŹ ŻABIENIEC (tunel)','b','Tunel średnicowy w budowie; drążenie wstrzymane do wyboru nowego wykonawcy',[('Łódź Polesie',19.44,51.777),'Łódź Koziny','Łódź Żabieniec'])
add('622','PODŁĘŻE - SZCZYRZYC - TYMBARK','b','Nowa linia, odcinek w budowie',['Podłęże','Gdów'])
add('622','PODŁĘŻE - SZCZYRZYC - TYMBARK','b','Nowa linia, odcinek w budowie',['Szczyrzyc','Tymbark'])
exec(open('extra.py').read())
add('434','GOLENIÓW - PORT LOTNICZY SZCZECIN','a','',['Mosty','Port Lotniczy Szczecin Goleniów'])
add('322','KŁODZKO NOWE - STRONIE ŚLĄSKIE','b','Odbudowa linii',['Lądek Stójków','Stronie Śląskie'])
add('284','LEGNICA - JERZMANICE ZDRÓJ','r','Ruch pociągów wstrzymany przez cały rozkład jazdy 2026/2027',['Złotoryja','Jerzmanice-Zdrój'])
add('368','SZAMOTUŁY - MIĘDZYCHÓD','u','Linia wyłączona z użytku przez PLK',['Szamotuły',('Pniewy Szamotulskie',16.262,52.517),('Sieraków Wielkopolski',16.08,52.645),('Międzychód',15.89,52.60)])
segs=[x for x in segs if not (x[0][0] in 'NW' and x[0]!='WKD' and names[x[0]] in('Horyniec-Zdrój - Werchrata','Nałęczów Wąskotorowy - Nałęczów','Rogów Towarowy Wąskotorowy - Rogów Osobowy Wąskotorowy','Gniezno - Gniezno Wąskotorowe','Środa Wielkopolska - Środa Wielkopolska Wąskotorowa','Starachowice Wschodnie Wąskotorowe - Starachowice Wschodnie'))]
# BADPT: punkty wymuszające zawrotkę
for x in segs:
    x[3][:]=[v for j,v in enumerate(x[3]) if not (x[0]=='91' and 'Rozrządowa' in nodes[v]['n']) and not (x[0]=='3' and nodes[v]['n']=='Słubice')]
    x[3][:]=[v for j,v in enumerate(x[3]) if j==0 or v!=x[3][j-1]]
# DUP: krótkie łącznice bez własnych stacji
_c=C.defaultdict(set)
for x in segs:
    for v in x[3]: _c[v].add(x[0])
_drop={x[0] for x in segs if x[0].isdigit() and int(x[0])>=440 and x[0] not in('447','448','622','550','552')}
_drop={l for l in _drop if all(len(_c[v]-_drop)>0 for x in segs if x[0]==l for v in x[3])}|{'737'}
print('pominięte łącznice',sorted(_drop))
segs=[x for x in segs if x[0] not in _drop]
for n_,s_,_,ids_ in segs:
    for a,b,c_ in zip(ids_,ids_[1:],ids_[2:]):
        p,q,r_=[nodes[v]['p'] for v in(a,b,c_)];d1,d2=dist(p,q),dist(q,r_)
        cs=((q[0]-p[0])*(r_[0]-q[0])+(q[1]-p[1])*(r_[1]-q[1]))/max(1e-9,d1*d2)
        if cs<-.5: print('ZAWROTKA',n_,s_,[nodes[v]['n'] for v in(a,b,c_)],round(d1,1),round(d2,1))
# STYKI: linie, które w wykazie zaczynają się dopiero za stacją węzłową
def _styk(l,a,b):
    ia=[i for i,x in enumerate(nodes) if x['n']==a]
    for x in segs:
        if x[0]!=l: continue
        for e in(0,-1):
            if nodes[x[3][e]]['n']==b or nn(nodes[x[3][e]]['n'])==nn(b):
                v=min(ia,key=lambda i:dist(nodes[i]['p'],nodes[x[3][e]]['p']))
                if v not in x[3]: x[3][:]=[v]+x[3] if e==0 else x[3]+[v];print('styk',l,a,b,x[1])
def _nowy(n,lon,lat):
    nodes.append(dict(n=n,p=xy(lon,lat),a=1,f=0,h=False));byname[nn(n)].append(len(nodes)-1);return len(nodes)-1
def _st(n): return [i for i,x in enumerate(nodes) if x['n']==n][0]
def _odc(l,nazwa,st,ids,nota=''): segs.append([l,st,nota,[_st(i) if isinstance(i,str) else i for i in ids]]);names.setdefault(l,nazwa);print('dodane',l,nazwa)
segs=[list(x) for x in segs]
for x in segs:   # pociągi jadą dalej, choć stacja końcowa odcinka nie ma peronu
    e=(nodes[x[3][0]]['n'],nodes[x[3][-1]]['n'])
    if x[1]=='u' and (x[0],)+e in {('20','Warszawa ZOO','Warszawa Praga'),('277','Siechnice','Wrocław Brochów'),('541','Łódź Andrzejów Szosa','Łódź Olechów')}: x[1],x[2]='a','';print('czynny',x[0],e)
_odc('510','Warszawa Główna Towarowa - Warszawa Aleje Jerozolimskie','a',['Warszawa Zachodnia peron 9','Warszawa Aleje Jerozolimskie'])
_odc('509','Warszawa Główna Towarowa - Warszawa Gdańska','b',['Warszawa Gdańska',_nowy('Warszawa Ulrychów',20.9251,52.2405)],'Linia towarowa, przystanek Ulrychów w budowie');nodes[-1]['a']=0
_odc('507','Warszawa Główna Towarowa - Warszawa Gołąbki','b',['Warszawa Ulrychów','Warszawa Gołąbki'],'Linia towarowa, przystanek Ulrychów w budowie')
_odc('625','Sucha Beskidzka Północ - Sucha Beskidzka Południe','a',['Zembrzyce',_nowy('Sucha Beskidzka Zamek',19.6032,49.7437),'Maków Podhalański'])
_odc('624','Kraków Zabłocie - Kraków Bonarka','a',['Kraków Zabłocie',[i for i,x in enumerate(nodes) if x['n'].startswith('Kraków Podgórze')][0]])
_odc('696','Tychy Miasto - Tychy Lodowisko','a',['Tychy Grota Roweckiego',_nowy('Tychy Lodowisko',19.0009,50.1077)])
_c0=_nowy('Stalowa Wola Charzewice',22.0252,50.6031)
print('Charzewice',sorted((round(dist(x['p'],nodes[_c0]['p']),1),x['n']) for x in nodes)[:7])
_odc('565','Charzewice - Stalowa Wola Rozwadów Towarowa','a',['Pilchów',_c0,'Stalowa Wola Centrum'])
for x in nodes: x['n']={'Kraków Podgórze P2':'Kraków Podgórze','Żurawica':'Żurawica Osobowa'}.get(x['n'],x['n'])
for a in [('274','Wrocław Główny','Wrocław Grabiszyn'),('275','Wrocław Muchobór','Wrocław Nowy Dwór'),('285','Świdnica Miasto','Świdnica Przedmieście'),('146','Częstochowa Aniołów','Rząsawa'),('71','Tarnobrzeg Ocice','Chmielów Zagumnie'),('74','Tarnobrzeg Sobów','Tarnobrzeg Olszynka'),('234','Gdańsk Kiełpinek','Gdańsk Kokoszki')]: _styk(*a)
_styk('118','Kraków Mydlniki','Kraków Młynówka');_styk('309','Kłodzko Miasto','Kłodzko Książek');_styk('318','Dzierżoniów Śląski','Bielawa Zachodnia')
json.dump(dict(nodes=nodes,segs=segs,names=names),open('net.json','w'))
print(len(nodes),sum(x['a'] for x in nodes),len(segs),len({s[0] for s in segs}))
km=C.Counter()
for n,s,_,ids in segs: km[s]+=sum(dist(nodes[a]['p'],nodes[b]['p']) for a,b in zip(ids,ids[1:]))
print(km)
for x in log: print(*x)
print('--- skoki');
for n,s,_,ids in segs:
    for a,b in zip(ids,ids[1:]):
        d=dist(nodes[a]['p'],nodes[b]['p'])
        if d>17: print(n,s,nodes[a]['n'],nodes[b]['n'],round(d),end=' ; ')
A={nn(r[3]) for r in rows if r[5]};B={nn(x['n']) for x in nodes if x['a']};print('\nbrak aktywnych:',[r[3]+' '+r[0] for r in rows if r[5] and nn(r[3]) in A-B])
print('--- remont/budowa');[print(n,s,nodes[i[0]]['n'],'-',nodes[i[-1]]['n'],'|',t) for n,s,t,i in segs if s in'rb']
