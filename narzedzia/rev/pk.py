# python3 -I pk.py klucz → out/klucz.pkl : przystanki, przebieg ulicami, kursy na 31 dni
import sys,zipfile,csv,io,re,math,pickle,heapq,json,bisect,time,collections as C
sys.path.insert(0,'/sciezka/robocza/rev')
from datetime import date,timedelta
from pcfg import PK,AG
B='/sciezka/robocza/';key=sys.argv[1];cf=PK[key];city='city' in cf;t00=time.time()
OK_=cf.get('okno');csv.field_size_limit(10**8);KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32);D=math.dist
F0=date(2026,12,29);N=31;ds=lambda d:d.strftime('%Y%m%d');WD='monday tuesday wednesday thursday friday saturday sunday'.split();HOL={'20270101','20270106','20261224','20261225','20261226','20261227','20261231'}-set(cf.get('niedz',[]))
small={'I','W','NA','OD','DO','POD','PRZY','Z','IM.','UL.','OS.','PL.','AL.','NAD','ZA','KOŁO'};keep={'FAT','PKP','ZOO','AWF','PKS','D.A.','DPS','OSP','GS','SP','II','III','IV','VI','VII','CPN','ORLEN','AGH','KS','NZOZ','GOK','UG','PGR','POM','LO','ZUS','MZK','P+R','NFZ','CH','M1'}
def wst(f,n): # drobiazgi pojedynczych miast: numery słupków, numery dróg, „na żądanie”
    n=re.sub(r'\s*\[(NŻ|nż)\]|,?\s*\(?na żądanie\)?','',n).replace('""','"')
    if f=='tarnow': n=re.sub(r'\s+\d\d\s*(?=-|$)',' ',re.sub(r'^Tarnów, ','',n));n=re.sub(r'\s+-\s*(?=\S)',' - ',n)
    if f in('koszalin','krosno','zabki','lomianki'): n=re.sub(r'\s+\d{2,3}[A-Z]?$','',n.strip())
    if f=='wloclawek': n=re.sub(r'\s+\d\d[A-Z]?$','',re.sub(r'\s*\bn/ż$','',n.strip()))
    if f=='zywiec': n=re.sub(r'\s*\(\d+\)$','',n)
    if f=='piotrkow':
        n=re.sub(r'\s*/[^/]*/|\s*/do .*$|\s*\((końcowy|do Rakowa)\)$|\s*II$','',n).strip(' .');n=re.sub(r'\s+\d\d$','',n).strip(' .');n=re.sub(r'\s*-?\s*(koniec|pętla)$','',n)
        for x,y in(('Aleje ','Al. '),('Armii Kraj.','Armii Krajowej'),('A.Krajowej','Armii Krajowej'),('Woj.Polskiego','Wojska Polskiego'),('W.Polskiego','Wojska Polskiego'),('Dworzec kolejowy','Dworzec Kolejowy'),('Pl. ','Plac '),('Żródlana','Źródlana'),('Rakowska Szpital','Rakowska - Szpital'),('Michałowska Rolnicza','Michałowska - Rolnicza'),('Jeziorna Regatowa','Jeziorna - Regatowa')):n=n.replace(x,y)
        n=re.sub(r'Krak(\.|owskie) Przedm(ieście)?\.?$','Krakowskie Przedmieście',re.sub(r'\b(Al|Os)\.(?=\S)',r'\1. ',n));n=re.sub(r'Armii Krajowejowej','Armii Krajowej',n);n=re.sub(r'(?<!800)\s*-\s*(\w)',lambda m:' - '+m[1].upper(),n)
    if f=='grudziadz': n=n.replace(' / ','/').replace('al. 23','Aleja 23');n={'Tarpno':'Pętla Tarpno','Rządz':'Pętla Rządz'}.get(n,n)
    if f=='nowysacz':
        n=re.sub(r'\s+',' ',n).strip();n=re.sub(r'\s*-?\s*przyst\. ?końcowy$|\s+st\. ?\d+$','',n);n=re.sub(r'\s*-?\s*(pętla|Pętla|końcowy)$','',n)
        for x,y in(('Dw. Aut. MPK','Bulwar Narwiku - Dw. MPK'),('Dw. MPK','Dworzec MPK'),('Dw. PKP','Dworzec PKP'),('Oś. zdrowia','Ośrodek Zdrowia'),('Oś.zdrowia','Ośrodek Zdrowia'),('Kościoł','Kościół'),('Wiełogłowy','Wielogłowy'),('Oś. ','Os. '),('os.G','os. G'),('ul.','ul. '),('ul  ','ul. '),('ul Gaj','ul. Gaj'),(' II(',' II ('),('Rejtana-Śn','Rejtana - Śn'),('Nawojowska-Gr','Nawojowska - Gr'),('ośrodek Jord','Ośrodek Jord'),('Aleja ','Al. ')):n=n.replace(x,y)
        n=re.sub(r'(?<=- )([a-ząćęłńóśźż])(?!l\.|s\.|oło)',lambda m:m[1].upper(),re.sub(r'\s+',' ',n)).strip(' -')
    if f=='przemysl':
        n=re.sub(r'\s*-\s*kier\..*$|\s*-?\s*KOŃCOWY$|\s*\bN/Ż\b|\s*-?\s*końcowy$|\s+-\s+Przemyśl/Wapowce$','',n);n=re.sub(r'\s*-?\s*PĘTLA$','',n);n=re.sub(r'\s*-\s*',' - ',n);n=re.sub(r'(OS\.|PL\.)(?=\S)',r'\1 ',n);n=re.sub(r'\s+',' ',n).strip(' -').replace('PASTURA','PASTEURA').replace('OPALINSKIEGO','OPALIŃSKIEGO').replace('3 - GO','3-GO').replace('29 - GO','29-GO').replace('WYB. ','WYBRZEŻE ').replace('BOH. ','BOHATERÓW ').replace('SKR','SKRZYŻOWANIE') if not n.startswith('KUŃKOWCE') else re.sub(r'\s*-\s*kier\..*$','',n)
        n=' '.join(w if w in('II','III','I','MZK','DPS','PKS','PKP','WOP','PPRD','LO','PGK','WORD','ZOL','PANS','PWSW','PWIK','AWP','TBS','S.A.','N/Ż') else w.lower() if w in('OS.','PL.') else w.capitalize() for w in n.split());n=re.sub(r'(?<=[-/.])[a-ząćęłńóśźż]',lambda m:m[0].upper(),n).replace('-Go','-go').replace("Mcdonald's","McDonald's")
        n=n.replace('pl. ','Pl. ').replace('os. ','Os. ')
    if f=='stargard':
        if n.startswith('ZCP'):return 'Centrum Przesiadkowe ZCP'
        n=re.sub(r'\s+NŻ$|\b0\d\b|\b1\d\b(?! POŁ)','',n);n=re.sub(r'\s*-?\s*(KOŃCOWY|POCZĄTKOWY|TYMCZASOWY)$','',n);n=re.sub(r'(\s*-\s*)+',' - ',re.sub(r'\s+',' ',n)).strip(' -')
        n=' '.join(w if w in('LO','DKK','JP','II','IV','TBS','ZUS','RWN','CD') else w.lower() if w in('NA','NAD','I','UL.','KIER.') else w.capitalize() for w in n.split())
        n=n.replace('Gdańska - Łakowa','Gdańska - Łąkowa')
        n=re.sub(r'(?<=[-/.])[a-ząćęłńóśźż]',lambda m:m[0].upper(),n)
    if f=='szczytno': n=re.sub(r'\s*\d\d\s*\([\d_]+\)$','',n)
    if f=='zakopane': n=re.sub(r'\s+st\. ?\d+$','',n)
    if f=='opoczno': n=re.sub(r'\s*/\s*([^/]+?)\s*/\s*$',r' - \1',re.sub(r'\s*/\s*posesja[^/]*/','',n))
    if f=='zamosc': n=re.sub(r'\s*(Nr [\d, ]+)?\s*(\[[^\]]*\])?\s*$','',n)
    if f=='gorzow': n=n.replace(' (gr. strefy)','')
    if f=='powiat_minski': n=re.sub(r'\s*/(Dw\. PKP)/',r' - \1',n)
    if f.startswith('walbrzych'): n=re.sub(r'\s+-\s*(?=\S)',' - ',n)
    if f=='oborniki_slaskie': n=re.sub(r'\s+(P/W )?[PL]$','',re.sub(r',?\s*ul:\s*',', ul. ',n))
    if f=='powiat_olecki': n=re.sub(r'\s*\(skrzyżowanie z drogą[^)]*\)|\s*\bn/ż','',n)
    if f in('czosnow','wschod_express'): n=re.sub(r',?\s*\((DW \d+|DG|DP|DW|DK)\)','',n)
    if f=='augustow': n=re.sub(r'\s*/\s*(?=\w)','/',re.sub(r'\s*\(n/ż\)','',n))
    if f=='swietokrzyskie':
        n=re.sub(r'\s*\[[^\]]*\]|\bDD\d\b','',n.replace('|',' / ')) if '|' not in n else re.sub(r'\s*\|\s*',', ',n);o=[]
        for x in n.split('/'):
            x=re.sub(r'\(\s*\)','',re.sub(r'\b(skrz\.?|dg|dw|dk|dp)(?=[\s)./]|$)\.?','',re.sub(r'^[\d ]+[A-Z]{0,2}\b\s*(?=\(|$|[a-ząćęłńóśźż])','',x.strip()))).strip(' ,.-')
            if x.startswith('(') and x.endswith(')') and x.count('(')==1: x=x[1:-1]
            if x and not re.fullmatch(r'[\d ]+[A-Z]?',x) and x.lower() not in [y.lower() for y in o]: o.append(x)
        n=re.sub(r'\s+\d\d$','',', '.join(o)) or n;n=re.sub(r'\s+-\s*(?=\S)',' - ',n)
        if n.count('(')!=n.count(')'): n=re.sub(r'\s*\([^)]*$','',n) if n.count('(')>n.count(')') else n.replace(')','')
    return n.strip()
def clean(f,n):
    n=wst(f,n)
    n=re.sub(r'\s+',' ',n.replace('\xa0',' ').replace('\n',' ')).strip()
    n=re.sub(r',(?=\S)',', ',re.sub(r'\bul\.(?=\S)','ul. ',n));n=re.sub(r'\s*\[tech\]|\s*\(n/ż\)','',n)
    if f=='g_tribus': n=re.sub(r'\s*\((p[A-Z]|\d)[^)]*\)$','',n)
    if f in('g_pks_nova','g_pks_nova_suprasl','g_pks_opoczno'):
        n=re.sub(r'\b(DP|DG|DW|DK|DR|NR|dp|dg|nr)\b\.?\s*(?=\d|$|DR|DP|DG|DW|DK)','',n);n=re.sub(r'\bL?\d+/P\d+\b|\b\d{3,}[A-Z]{0,2}(/[\d/A-Za-z]+)*\b|\b\d+/\d+(/\d+)*\b|\b(DP|DG|DW|DK|DR|NR)\b|\bL\d\d\b|\b[Dd][gpGP]\d+[a-zA-Z]*','',n)
    if f=='gdynia': n=n.replace('"','')
    n=re.sub(r'\s*\((NŻ|nż)\)','',n)
    if f=='bialystok': n=re.sub(r'\s*st\. ?\d+','',re.sub(r'\s*\(\d+\)$','',n))
    if f=='gzm': n=re.sub(r'\s+nż$','',n)
    if f in('rzeszow','pks_rzeszow'): n=n.replace('/ ','/')
    if f in('g_bielsko_biala','g_opole','g_konin'): n=re.sub(r'\s*\(\d+(-\d+)?\)$','',n).rstrip(' .')
    if f in('g_elk','g_pila','g_oswiecim','g_skarzysko_kamienna','g_tomaszow_mazowiecki','lomza','kalisz'):
        n=re.sub(r'\s*\([\d./-]+[a-zA-Z]?(/\d+[A-Z]?)?\)\s*$','',n);n=re.sub(r'\s*[/\\]\s*(\d+[A-Z]?|[A-Z])$','',n);n=re.sub(r'\s+\d{2}[A-Z]?$','',n).replace(' — ',' – ');n=re.sub(r'(?<=\w)-\s+(?=ul|\w)',' - ',n)
    if f=='lomza': n=' '.join(w.capitalize() if w.isupper() and len(w)>2 and w not in keep else w for w in n.split())
    if f in('g_pks_nova','g_pks_nova_suprasl'): # numery dróg i słupków w nawiasach
        n=re.sub(r'\(\s*(?:[Dd][wWkKgGpP]\s*)?[\d/ ]*[a-z]?\s*\)+',' ',n);n=re.sub(r'/\d+\)|,?\s*\b[PL]\s?\d{3,}[a-z]?/\d+|\(\s*\)|(?<!\S)\)','',n)
        n=re.sub(r',?\s*/\s*0\d\b','',n)
        if n.count('(')<n.count(')'): n=n.replace(')','')
        n=re.sub(r'\s+([/,)])',r'\1',re.sub(r'\s{2,}',' ',n)).strip(' /,')
    n=re.sub(r'\s*,?\s*\b(n[./]?\s?ż\.?|N[./]?Ż\.?)(?=\s|$)','',n)
    n=re.sub(r'\s+\d{2,4}$','',n) if f in('gdansk','wejherowo','lodz_zbk','pks_rzeszow','g_tribus','jaslo','kalisz_inni','rzeszow','gdynia') else n
    n=re.sub(r'\s+([,/])',r'\1',re.sub(r'\s{2,}',' ',n)).strip(' ,/–-');n=re.sub(r',\s*(I{1,3}|IV)$',r' \1',n)
    def cap(w,i):
        u=w.strip('(),"')
        return w if u in keep or city and len(u)<4 else w.lower() if w.upper() in small and (i or w.upper() in('UL.','OS.')) else re.sub(r"(^|[-/(.\"])(\w)",lambda m:m[1]+m[2].upper(),w.lower())
    W=n.split()
    if sum(c.isupper() for c in n)>.6*sum(c.isalpha() for c in n) and len(n)>3: n=' '.join(cap(w,i) for i,w in enumerate(W))
    elif W and len(W[0])>3 and W[0].strip(',').isupper() and not any(x in W[0] for x in keep): n=' '.join(cap(w,i) if w.isupper() and len(w)>3 else w for i,w in enumerate(W))
    return re.sub(r'\bIi\b','II',n[:1].upper()+n[1:])
zid={};name={};pos={};trips={};lineno={};agid={};agsub=[];st=C.defaultdict(list);shp=C.defaultdict(list);feedof={};nosh=set()
sec=lambda x:sum(int(p)*q for p,q in zip(x.split(':'),(3600,60,1)))
for fi,f in enumerate(cf['feeds']):
    z=zipfile.ZipFile(f'{B}pks/z/{f}.zip');P_=lambda s:f'{fi}|{s}'
    def rd(n):
        m=[x for x in z.namelist() if x.split('/')[-1]==n]
        return csv.DictReader(io.TextIOWrapper(z.open(m[0]),'utf-8-sig')) if m else iter(())
    ags={a.get('agency_id') or '':a['agency_name'].strip() for a in rd('agency.txt')};one=next(iter(ags.values()))
    R={}
    for r in rd('routes.txt'):
        t=r['route_type']
        if not(t in('3','11','800') or t.startswith('7')): continue
        ai=r.get('agency_id') or '';a=ags.get(ai) or (one if not ai or len(ags)==1 else 'Przewoźnik lokalny')
        if any(a.startswith(s) for s in cf.get('skip',[])): continue
        a='' if city else AG.get(a,a);no=re.sub(r'\s*\(PKS\)','',r['route_short_name'] or (r['route_long_name'] if f=='bialystok' else '')).strip()
        if len(no)>6: no=no.split()[0] if len(no.split()[0])<=4 and no.split()[0].isalnum() else ''
        R[r['route_id']]=(a,no,'' if no else r.get('route_long_name') or r['route_short_name'] or r['route_id'])
    tr={t['trip_id']:t for t in rd('trips.txt') if t['route_id'] in R}
    days=C.defaultdict(set);ex=set();lo,hi='9','0'
    for r in rd('calendar.txt'):
        a,b=[date(int(r[k][:4]),int(r[k][4:6]),int(r[k][6:])) for k in('start_date','end_date')];lo=min(lo,r['start_date']);hi=max(hi,r['end_date']);a=max(a,F0-timedelta(60));b=min(b,F0+timedelta(120))
        w=[r[k]=='1' for k in WD]
        while a<=b:
            if w[a.weekday()]: days[r['service_id']].add(ds(a))
            a+=timedelta(1)
    for r in rd('calendar_dates.txt'):
        (days[r['service_id']].add if r['exception_type']=='1' else days[r['service_id']].discard)(r['date']);ex.add(r['date'])
        if r['exception_type']=='1': lo=min(lo,r['date']);hi=max(hi,r['date'])
    if OK_:
        for q in days: days[q]={d for d in days[q] if OK_[0]<=d<=OK_[1]}
        lo,hi=OK_
    use=C.Counter(d for t in tr.values() for d in days[t['service_id']]);td=lambda s:date(int(s[:4]),int(s[4:6]),int(s[6:]));full=C.defaultdict(list)
    for d,n in use.items():
        if d[4:] not in('1031','1101','1102'): full[td(d).weekday()].append((n,d)) # Wszystkich Świętych to osobny rozkład
    if use: lo,hi=max(lo,min(use)),min(hi,max(use))
    z_=0
    for i in range(N): # dłuższa dziura w kursach = rozkład się tam kończy, a nie przestaje jeździć
        z_=0 if use[ds(F0+timedelta(i))] else z_+1
        if z_>4 and i>4 and ds(F0+timedelta(i))<=hi: hi=ds(F0+timedelta(i-z_));break
    a=td(lo)
    while a<=td(hi):
        if ds(a) not in use and ds(a) not in HOL: full[a.weekday()].append((0,ds(a)))
        a+=timedelta(1)
    sub=0;DAY=[];none_=[]
    for i in range(N):
        d=F0+timedelta(i);s=ds(d);hol=s in('20270101','20270106')
        wk=max((n for q in range(5) for n,_ in full.get(q,[])),default=0);sn=max((n for n,_ in full.get(6,[])),default=0)
        if lo<=s<=hi and not(hol and use[s]>.6*wk>1.2*sn): DAY.append(s);continue
        sub|=1<<i
        w=6 if s in HOL else d.weekday();l=[x for x in full.get(w,[]) if x[1] not in HOL] or [x for q in(range(5) if w<5 else (6,5)) for x in full.get(q,[]) if x[1] not in HOL] or ([x for q in range(5) for x in full.get(q,[])] if w<5 else [])
        if not l: DAY.append('brak');none_.append(s);continue
        top=max(l)[0];l=[x for x in l if x[0]>=.8*top] or l;DAY.append(min(l,key=lambda x:abs((td(x[1])-d).days))[1])
    sp0,sp1=cf.get('span',{}).get(f,(0,N));mask={s:sum(1<<k for k,d in enumerate(DAY) if d in v and sp0<=k<sp1) for s,v in days.items()};sub&=sum(1<<k for k in range(sp0,sp1));tr={k:t for k,t in tr.items() if mask.get(t['service_id'])}
    for t in tr.values():
        a=R[t['route_id']][0]
        if a not in agid: agid[a]=len(agid);agsub.append(0)
        agsub[agid[a]]|=sub
    for r in rd('stops.txt'):
        try: q=xy(float(r['stop_lon']),float(r['stop_lat']))
        except ValueError: continue
        if abs(q[0])<400 and abs(q[1])<400: s=P_(r['stop_id']);name[s]=clean(f,r['stop_name']);pos[s]=q;feedof[s]=f;zid[s]=r.get('zone_id') or ''
    for r in rd('stop_times.txt'):
        t=r['trip_id'];s=P_(r['stop_id'])
        if t not in tr or s not in pos: continue
        tech=r.get('pickup_type')=='1'==r.get('drop_off_type')
        st[P_(t)].append([float(r['stop_sequence']),s,sec(r['arrival_time']) if r['arrival_time'] else None,sec(r['departure_time']) if r['departure_time'] else None,tech])
    want={t.get('shape_id') for t in tr.values()}-{None,''}
    for r in rd('shapes.txt'):
        if r['shape_id'] in want and float(r['shape_pt_lat'])>45: shp[P_(r['shape_id'])].append((int(r['shape_pt_sequence']),*xy(float(r['shape_pt_lon']),float(r['shape_pt_lat']))))
    for k,t in tr.items(): trips[P_(k)]=((agid[R[t['route_id']][0]],*R[t['route_id']][1:]),mask[t['service_id']],P_(t['shape_id']) if t.get('shape_id') and (cf.get('luki') or f not in cf.get('roads',{})) else None,f)
    print(key,f,'linie',len({trips[P_(k)][0] for k in tr}),'kursy',len(tr),'ważny',lo,hi,'dni zastępcze',bin(sub).count('1'),'bez danych',none_[:3],len(none_),'kursów wg dni',[use[d] for d in DAY[:14]])
shp={k:[p[1:] for p in sorted(v)] for k,v in shp.items()};shp={k:[p for i,p in enumerate(v) if not i or p!=v[i-1]] for k,v in shp.items()}
for t,l in list(st.items()):
    l.sort()
    while l and l[0][4]: l.pop(0)
    while l and l[-1][4]: l.pop()
    l=[s for s in l if not s[4]]
    for s in l:
        if s[2] is None: s[2]=s[3]
        if s[3] is None: s[3]=s[2]
    kn=[i for i,s in enumerate(l) if s[2] is not None]
    if len(kn)<2: del st[t];continue
    l=l[kn[0]:kn[-1]+1];kn=[i-kn[0] for i in kn]
    for a,b in zip(kn,kn[1:]):
        for i in range(a+1,b): l[i][2]=l[i][3]=round(l[a][3]+(l[b][2]-l[a][3])*(i-a)/(b-a))
    if any(b[2]<a[3] for a,b in zip(l,l[1:])): # godziny wstecz: błąd w danych
        o=[l[0]]
        for s in l[1:]:
            if s[2]>=o[-1][3]: o.append(s)
        l=o
    if len(l)<2: del st[t];continue
    st[t]=l
if key=='pksjar': # plik ma jedną „linię” na wszystko: dzielimy według końców trasy
    for t,l in st.items(): v=trips[t];trips[t]=((v[0][0],'',' - '.join(sorted((name[l[0][1]],name[l[-1][1]])))),*v[1:])
# --- przystanki w złym miejscu: dojazd z każdej strony byłby niemożliwy (ponad 85 km/h). Bierzemy dobry punkt o tej samej nazwie albo miejsce między sąsiadami
def popraw():
    KT=C.defaultdict(C.Counter);tw=C.defaultdict(list);ruch=[]
    for s,n in name.items(): tw[n].append(s)
    for l in st.values():
        for i,s in enumerate(l):
            a=l[i-1] if i else None;b=l[i+1] if i+1<len(l) else None
            KT[s[1]][a and a[1],a and (s[2]-a[3])//60,b and b[1],b and (b[2]-s[3])//60]+=1
    zle=lambda d,m: d>1.6 and d/(m+1)*60>85
    def ocena(s,p):
        z=n=0;L=0
        for (a,ma,b,mb),c in KT[s].items():
            for o,m in((a,ma),(b,mb)):
                if o is None or o==s: continue
                d=D(pos[o],p);n+=c;z+=c*zle(d,m);L+=c*max(0,d-(m+1)/60*85)
        return z/max(1,n),L/max(1,n)
    for _ in range(4):
        zm=0;K=sorted(((ocena(s,pos[s]),s) for s in list(KT)),key=lambda x:-x[0][1]*(x[0][0]>.45))
        for (z,L),s in K:
            z,L=ocena(s,pos[s])
            if z<=.45: continue
            kand=[(ocena(q,pos[q]) and ocena(s,pos[q]),D(pos[q],pos[s]),pos[q],'bliźniak') for q in tw[name[s]] if q!=s and D(pos[q],pos[s])>.4]
            kand=[k for k in kand if k[0][0]<.12]
            if kand: b=min(kand,key=lambda k:(k[0],k[1]))
            else:
                w=[(c,a,b,ma,mb) for (a,ma,b,mb),c in KT[s].items() if a and b and a!=b and D(pos[a],pos[b])/(ma+mb+1)*60<75 and D(pos[a],pos[s])+D(pos[s],pos[b])>1.7*D(pos[a],pos[b])+2]
                if not w: continue
                c,a,b_,ma,mb=max(w);t=(ma+.5)/(ma+mb+1);p=(pos[a][0]+(pos[b_][0]-pos[a][0])*t,pos[a][1]+(pos[b_][1]-pos[a][1])*t);o=ocena(s,p)
                if o[0]>.12: continue
                b=(o,D(p,pos[s]),p,'między sąsiadami')
            print(key,'PRZENIESIONY',name[s],'o',round(b[1],1),'km:',b[3]);pos[s]=b[2];zm+=1;ruch.append(s)
        if not zm: break
    # w pojedynczym kursie wpisany zły z dwóch przystanków o tej samej nazwie
    zam=C.Counter()
    for t,l in st.items():
        for i,s in enumerate(l):
            S_=[(l[j][1],m) for j,m in((i-1,(s[2]-l[i-1][3])//60 if i else 0),(i+1,(l[i+1][2]-s[3])//60 if i+1<len(l) else 0)) if 0<=j<len(l)]
            if len(tw[name[s[1]]])<2 or not any(zle(D(pos[o],pos[s[1]]),m) for o,m in S_): continue
            k=[(sum(D(pos[o],pos[q]) for o,m in S_),q) for q in tw[name[s[1]]] if D(pos[q],pos[s[1]])>.4 and not any(zle(D(pos[o],pos[q]),m) for o,m in S_)]
            if k: q=min(k)[1];zam[name[q],round(D(pos[q],pos[s[1]]),1)]+=1;s[1]=q
    for (n,d_),c in zam.most_common(): print(key,'ZAMIENIONY',n,d_,'km, kursów',c)
    # koniec trasy nie do osiągnięcia: ucinamy
    n=0;zu=C.Counter()
    for t,l in list(st.items()):
        while len(l)>2 and D(pos[l[0][1]],pos[l[1][1]])/((l[1][2]-l[0][3])//60+1)*60>150 and D(pos[l[0][1]],pos[l[1][1]])>4: zu[name[l[0][1]],name[l[1][1]]]+=1;l.pop(0);n+=1
        while len(l)>2 and D(pos[l[-1][1]],pos[l[-2][1]])/((l[-1][2]-l[-2][3])//60+1)*60>150 and D(pos[l[-1][1]],pos[l[-2][1]])>4: zu[name[l[-2][1]],name[l[-1][1]]]+=1;l.pop();n+=1
    if n: print(key,'ucięte niemożliwe końce',n,dict(zu))
    # skok o ponad 8 km w minutę czy dwie: dane sklejają dwa różne kursy, zostaje dłuższy kawałek
    for t,l in list(st.items()):
        c=[i for i in range(1,len(l)) if D(pos[l[i-1][1]],pos[l[i][1]])>8 and D(pos[l[i-1][1]],pos[l[i][1]])/((l[i][2]-l[i-1][3])//60+1)*60>200]
        if c: q=max((l[a:b] for a,b in zip([0,*c],[*c,len(l)])),key=len);print(key,'SKLEJONY',name[l[c[0]-1][1]],name[l[c[0]][1]],len(l),'→',len(q));l[:]=q
        if len(l)<2: del st[t]
    zs=C.Counter()
    for l in st.values():
        for a,b in zip(l,l[1:]):
            if zle(D(pos[a[1]],pos[b[1]]),(b[2]-a[3])//60): zs[name[a[1]],name[b[1]],round(D(pos[a[1]],pos[b[1]]),1),(b[2]-a[3])//60]+=1
    for k,c in zs.most_common(8): print(key,'SKOK',*k,'x',c)
if key=='swiecie': # dwa słupki po 4 km od miasta: kładziemy je na drodze między sąsiednimi przystankami
    for s,n in name.items():
        if n=='Świecie (Dom Kultury)' and D(pos[s],(-58.8,-157.305))>.8: pos[s]=(-58.8,-157.305);print(key,'POPRAWIONY',n)
if key=='rybnik': # jedna linia ma w danych współrzędne sprzed 14 km: te same przystanki innych linii stoją dobrze
    DOB={'Rydułtowy Orłowiec':(-60.1,214.2),'Rydułtowy Piecowska':(-59.98,213.34),'Piece Gimnazjum':(-59.6,212.0),'Gaszowice Rydułtowska':(-59.65,211.33),'Gaszowice UG':(-59.55,210.55),'Jejkowice Centrum':(-56.46,210.98),'Niewiadom Kolonia Helena':(-56.4,212.3)}
    for s,n in name.items():
        if n in DOB and D(pos[s],DOB[n])>1.2: d_=sorted((D(pos[q],DOB[n]),q) for q in name if name[q]==n)[0];pos[s]=pos[d_[1]] if d_[0]<.5 else DOB[n];print(key,'POPRAWIONY',n)
popraw()
if __import__('os').environ.get('TYLKO'): raise SystemExit
used={s[1] for l in st.values() for s in l};grp={};G=[];by=C.defaultdict(list)
for s in used: by[name[s]].append(s)
for n,l in sorted(by.items()):
    left=set(l)
    while left:
        q=[min(left)];left.discard(q[0]);g=list(q)
        while q:
            a=q.pop();m=[b for b in left if D(pos[a],pos[b])<(.3 if city else .35)];left-=set(m);q+=m;g+=m
        for s in g: grp[s]=len(G)
        G.append([n,sorted(g)])
def cum(P):
    o=[0]
    for a,b in zip(P,P[1:]): o.append(o[-1]+D(a,b))
    return o
def segd(q,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/l)) if l else 0;c=(a[0]+dx*t,a[1]+dy*t);return D(q,c),c,t
def proj(P,cu,q,lo=0,hi=1e9):
    best=(1e9,lo,None);i=max(0,bisect.bisect_right(cu,lo)-1)
    for i in range(i,len(P)-1):
        if cu[i]>hi: break
        if cu[i+1]<lo: continue
        a,b=P[i],P[i+1];dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy;t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/l)) if l else 0;s=cu[i]+t*(cu[i+1]-cu[i])
        if s<lo-1e-6: t=min(1,(lo-cu[i])/max(1e-9,cu[i+1]-cu[i]));s=lo
        c=(a[0]+dx*t,a[1]+dy*t);d=D(c,q)
        if d<best[0]-1e-9: best=(d,s,c)
    return best
# --- drogi OSM dla przewoźników bez kształtów: węzły = skrzyżowania, dojście od słupka do najbliższej drogi
class Road:
    def __init__(s,f,pts):
        big={'motorway':.85,'trunk':.85,'primary':.9,'secondary':.95,'tertiary':1,'unclassified':1.15,'residential':1.25,'living_street':1.4,'service':1.8};near={(int(x//.5),int(y//.5)) for x,y in pts};cells={(a+i,b+j) for a,b in near for i in(-1,0,1) for j in(-1,0,1)}
        W=[(c,[(round(x,4),round(y,4)) for x,y in l]) for c,l in pickle.load(open(f'{B}pks/osm/{f}.pkl','rb'))]
        W=[(c,l) for c,l in W if c not in('residential','living_street','service') or any((int(x//.5),int(y//.5)) in cells for x,y in l)]
        n=C.Counter(p for _,l in W for p in set(l));s.g=C.defaultdict(list);s.e=[];s.c=C.defaultdict(list)
        for c,l in W:
            i=0
            for j in range(1,len(l)):
                if n[l[j]]>1 or j==len(l)-1:
                    q=l[i:j+1];i=j;k=len(s.e);L=cum(q)[-1]
                    if not L: continue
                    s.e.append((q,L,big[c]));s.g[q[0]].append((q[-1],L*big[c],k));s.g[q[-1]].append((q[0],L*big[c],k))
                    for a,b in zip(q,q[1:]):
                        m=int(D(a,b)/.2)+1
                        for u in {(int((a[0]+(b[0]-a[0])*x/m)//.25),int((a[1]+(b[1]-a[1])*x/m)//.25)) for x in range(m+1)}: s.c[u].append((a,b,k))
        s.m={}
    def snap(s,p):
        if p in s.m: return s.m[p]
        x,y=int(p[0]//.25),int(p[1]//.25);b={}
        for r in(1,3):
            for i in range(-r,r+1):
                for j in range(-r,r+1):
                    for u,v,k in s.c.get((x+i,y+j),()):
                        d,c,_=segd(p,u,v)
                        if k not in b or d<b[k][0]: b[k]=(d,c,u)
            if b and min(v[0] for v in b.values())<.25*r: break
        s.m[p]=sorted((d*(1 if s.e[k][2]<1.2 else 1.3),k,c,u) for k,(d,c,u) in b.items())[:3];return s.m[p]
    def path(s,p,q):
        A,Z=s.snap(p),s.snap(q)
        if not A or not Z: return None
        def ends(o):
            r={}
            for d,k,c,u in o:
                L,ln,w=s.e[k];i=L.index(u);
                for P,e in(([c]+L[:i+1][::-1],L[0]),([c]+L[i+1:],L[-1])):
                    x=d*4+cum(P)[-1]*w
                    if e not in r or x<r[e][0]: r[e]=(x,P)
            return r
        a,z=ends(A),ends(Z);best=(1e9,None);same=None
        for d1,k1,c1,u1 in A:
            for d2,k2,c2,u2 in Z:
                if k1==k2:
                    L,ln,w=s.e[k1];i,j=L.index(u1),L.index(u2);P=[c1]+(L[i+1:j+1] if j>i else L[j+1:i+1][::-1] if j<i else [])+[c2];x=(d1+d2)*4+cum(P)[-1]*w
                    if x<best[0]: best=(x,None);same=P
        lim=D(p,q)*2.6+4;h=[(x+.8*D(e,q),x,e,(0,0),-1) for e,(x,_) in a.items()];heapq.heapify(h);S={}
        while h:
            f,x,e,pr,k=heapq.heappop(h)
            if e in S: continue
            if f>=best[0] or x>lim: break
            S[e]=(pr,k)
            if e in z and x+z[e][0]<best[0]: best=(x+z[e][0],e)
            for v,w,k2 in s.g[e]:
                if v not in S: heapq.heappush(h,(x+w+.8*D(v,q),x+w,v,e,k2))
        e=best[1]
        if e is None: return same
        o=z[e][1][::-1];
        while True:
            pr,k=S[e]
            if k<0: break
            L=s.e[k][0];L=L if L[0]==pr and L[-1]==e else L[::-1];o=L[:-1]+o if o[0]==L[-1] else L+o;e=pr
        return a[e][1][:-1]+o
RO={f:Road(r,[pos[s] for s in used if feedof[s]==f]) for f,r in cf.get('roads',{}).items()};PAT={};RC={};bad=C.Counter()
def line_of(ids,sh,f):
    if sh in shp and len(shp[sh])>1: return shp[sh]
    k=tuple(ids)
    if k in PAT: return PAT[k]
    o=[pos[ids[0]]]
    for a,b in zip(ids,ids[1:]):
        if (a,b) not in RC: RC[a,b]=RO[f].path(pos[a],pos[b]) if f in RO else None
        r=RC[a,b]
        if not r: bad[name[a],name[b],round(D(pos[a],pos[b]),1)]+=1;r=[pos[a],pos[b]]
        o+=[p for p in r if p!=o[-1]]
    PAT[k]=o;return o
endw=C.Counter();thru=C.Counter()
for t,l in st.items():
    w=bin(trips[t][1]).count('1')
    for i,s in enumerate(l): (endw if i in(0,len(l)-1) else thru)[s[1]]+=w
if city:
    for g in range(len(G)):
        n,ss=G[g];a=[s for s in ss if endw[s]>thru[s]];b=[s for s in ss if s not in a and thru[s]]
        if not a or not b: continue
        ce=lambda l,w:tuple(sum(pos[s][i]*w[s] for s in l)/sum(w[s] for s in l) for i in(0,1));d=D(ce(a,endw),ce(b,thru));wa,wb=sum(endw[s] for s in a),sum(thru[s] for s in b)
        if d<.06 or min(wa,wb)<.04*(wa+wb): continue
        G[g][1]=[s for s in ss if s not in a]
        for s in a: grp[s]=len(G)
        G.append([n if 'pętla' in n.lower() or 'końcow' in n.lower() else n+' (końcowy)',a])
tram=pickle.load(open(f'{B}tram/out/{key}.pkl','rb')) if city else None
nm=lambda s:re.sub(r'[^a-ząćęłńóśźż0-9]','',s.lower())
def build():
    runs=C.defaultdict(C.Counter);V={}
    for t,l in st.items():
        m=[]
        for s in l:
            g=grp[s[1]]
            if m and m[-1][0]==g: m[-1][3]=s[3];continue
            m.append([g,s[1],s[2],s[3]])
        if len(m)<2: continue
        ln,M,sh,f=trips[t];q=tuple(x[0] for x in m);off=[(x[3] if i<len(m)-1 else x[2])//60 for i,x in enumerate(m)]
        if (ln,q) not in V: V[ln,q]=([x[1] for x in m],sh,f)
        runs[ln,q,tuple(b-a for a,b in zip(off,off[1:]))][off[0]]|=M
    cen=[(sum(pos[s][0] for s in g)/len(g),sum(pos[s][1] for s in g)/len(g)) for _,g in G];near=C.defaultdict(list);pre={}
    for k,(ids,sh,f) in V.items():
        P=line_of(ids,sh,f);cu=cum(P);at=0;o=[]
        for i,s in enumerate(ids):
            j=pos[ids[i-1]] if i else pos[s];d,p,c=proj(P,cu,pos[s],at,at+max(6 if city else 9,D(pos[s],j)*1.9+4) if i else 3);
            if d>.4 and i: # kształt odstaje: szukamy dalej
                d2,p2,_=proj(P,cu,pos[s],at)
                if d2<.15: p=p2
            o.append(p);at=p
        pre[k]=(P,cu,o)
        for g,p in zip(k[1],o):
            if len(near[g])<40: near[g].append((P,cu,p))
    snap=[]
    for g,(n,ss) in enumerate(G):
        c=cen[g];cand=[];sh={}
        for P,cu,p in near[g]:
            d,s,e=proj(P,cu,c,p-.25,p+.25);sh[id(P)]=(P,cu,p)
            if e and d<.4: cand.append((d,e))
        cand=[e for d,e in sorted(cand)[:12]];l=list(sh.values())[:25]
        snap.append(min(cand,key=lambda e:sum(min(.15,proj(P,cu,e,p-.25,p+.25)[0]) for P,cu,p in l)+.2*D(e,c)) if cand else c)
    shared={}
    if tram:
        tw=C.defaultdict(list)
        for j,(n,p) in enumerate(tram['G']): tw[nm(re.sub(r' \(pętla\)$','',n))].append((j,p,n.endswith('(pętla)')))
        for g,(n,ss) in enumerate(G):
            e=n.endswith(' (końcowy)');l=[(D(p,cen[g])+(.05 if lo!=e else 0),j,p) for j,p,lo in tw.get(nm(n[:-10] if e else n),[]) if D(p,cen[g])<(.06 if e or lo else .35)];c=min(l,default=None)
            if c and c[1] not in shared.values(): shared[g]=c[1];snap[g]=c[2]
    return runs,V,pre,snap,shared
runs,V,pre,snap,shared=build()
if city: # słupki, obok których punkt przystanku nie leży na drodze autobusu: osobny punkt o tej samej nazwie
    for _ in range(1):
        NP=C.defaultdict(dict);W=C.Counter()
        for (no,q,tm),c in runs.items(): W[no,q]+=sum(bin(v).count('1') for v in c.values())
        for k,(ids,sh,f) in V.items():
            P,cu,o=pre[k]
            for s,p in zip(ids,o): e=NP[s].setdefault((id(P),round(p,2)),[P,cu,p,0]);e[3]+=W[k]
        nw=0
        for g in range(len(G)):
            n,ss=G[g];off=[]
            for s in ss:
                l=sorted(((proj(P,cu,snap[g],p-.25,p+.25)[0],w) for P,cu,p,w in NP[s].values()));t=sum(w for _,w in l);a=0;med=0
                for d,w in l:
                    a+=w
                    if a>=t/2: med=d;break
                if l and med>.05 and D(snap[g],pos[s])>.05: off.append((s,t))
            if not off or len(off)==len(ss) and g not in shared: continue
            off.sort(key=lambda x:-x[1]);left=[x[0] for x in off]
            while left:
                c=[s for s in left if D(pos[s],pos[left[0]])<.12];left=[s for s in left if s not in c]
                if len(c)<len(ss) or g in shared:
                    G[g][1]=[s for s in G[g][1] if s not in c]
                    for s in c: grp[s]=len(G)
                    G.append([n,c]);nw+=1
        alive=[g for g in range(len(G)) if G[g][1]];ix={g:i for i,g in enumerate(alive)};G=[G[g] for g in alive];grp={s:ix[g] for s,g in grp.items()}
        print(key,'osobne słupki',nw,round(time.time()-t00));runs,V,pre,snap,shared=build()
def dp(P,tol):
    if len(P)<3: return P
    o=[False]*len(P);o[0]=o[-1]=True;S=[(0,len(P)-1)]
    while S:
        a,b=S.pop();m=(0,0)
        for i in range(a+1,b): m=max(m,(segd(P[i],P[a],P[b])[0],i))
        if m[0]>=tol: o[m[1]]=True;S+=[(a,m[1]),(m[1],b)]
    return [p for p,k in zip(P,o) if k]
weight=C.Counter();use=C.Counter();E={};far=[]
for (no,q,tm),c in runs.items(): weight[no,q]+=sum(bin(v).count('1') for v in c.values())
for (no,q),n in weight.items():
    for u,v in zip(q,q[1:]): use[min(u,v),max(u,v)]+=n
for (no,q),(P,cu,o) in sorted(pre.items(),key=lambda x:-weight[x[0]]):
    s=[proj(P,cu,snap[g],p-.25,p+.25)[1] for g,p in zip(q,o)]
    for i,(u,v) in enumerate(zip(q,q[1:])):
        k=(min(u,v),max(u,v))
        if k in E: continue
        a,b=s[i],s[i+1]
        if b<=a: a,b=o[i],max(o[i+1],o[i])
        j0,j1=bisect.bisect_right(cu,a+.012),bisect.bisect_left(cu,b-.012);L=dp([snap[u],*P[j0:j1],snap[v]],.0025);S=D(snap[u],snap[v]);ln=cum(L)[-1]
        if ln>S*3.5+2.5: far.append((round(ln,1),round(S,1),G[u][0],G[v][0]));
        if ln>S*6+(4 if city else 9): L=[snap[u],snap[v]]
        E[k]=L if u<v else L[::-1]
# odcinek nieprawdopodobnie długi jak na minuty z rozkładu: przy pętlach rzut przystanku trafia w inne okrążenie; szukamy najkrótszego kawałka którejkolwiek trasy
MI=C.defaultdict(list);LP=C.defaultdict(dict)
for (no,q,tm),c in runs.items():
    for u,v,m in zip(q,q[1:],tm): MI[min(u,v),max(u,v)]+=[m]*min(20,sum(bin(x).count('1') for x in c.values()))
for (no,q),(P,cu,o) in pre.items():
    for g in q: LP[g][id(P)]=(P,cu)
def miejsca(P,cu,q,r):
    """wszystkie przejścia trasy P obok punktu q (do r km): [(pozycja na trasie, odległość)]"""
    o=[];ost=None
    for i in range(len(P)-1):
        if min(P[i][0],P[i+1][0])-r>q[0] or max(P[i][0],P[i+1][0])+r<q[0] or min(P[i][1],P[i+1][1])-r>q[1] or max(P[i][1],P[i+1][1])+r<q[1]: continue
        d,c,t=segd(q,P[i],P[i+1])
        if d>r: continue
        x=cu[i]+t*(cu[i+1]-cu[i])
        if o and x-ost<.12:
            if d<o[-1][1]: o[-1]=(x,d)
        else: o.append((x,d))
        ost=x
    return o
pop=0;ZOST=[]
def dziwny(ln,S,m): return ln>S*1.35+.25 and ln/(m+1)*60>58 or ln>S*3+.6 and ln/(m+1)*60>38
for k,L in list(E.items()):
    u,v=k;S=D(snap[u],snap[v]);ln=cum(L)[-1];l=sorted(MI[k]);m=l[len(l)//2] if l else 99
    if not dziwny(ln,S,m): continue
    best=(ln*.85,None)
    for i,(P,cu) in LP[u].items():
        if i not in LP[v]: continue
        A_,B_=miejsca(P,cu,snap[u],.09),miejsca(P,cu,snap[v],.09)
        for a,da in A_:
            for b,db in B_:
                x=abs(b-a)+3*(da+db)
                if x<best[0]: best=(x,(P,cu,a,b))
    if best[1]:
        P,cu,a,b=best[1];r=a>b
        if r:a,b=b,a
        j0,j1=bisect.bisect_right(cu,a+.012),bisect.bisect_left(cu,b-.012);z=P[j0:j1]
        E[k]=dp([snap[u],*(z[::-1] if r else z),snap[v]],.0025);pop+=1;ln=cum(E[k])[-1]
    if dziwny(ln,S,m): ZOST.append((round(ln,2),round(S,2),m,G[u][0],G[v][0],snap[u],snap[v],use[k],k))
import sys as _s,os as _o;_s.path.insert(0,'.');from szpic import bez
LAT=pickle.load(open('../dbg/w_drogi.pkl','rb')) if _o.path.exists('../dbg/w_drogi.pkl') else {};lat=szp=0
for ln,S,m,nu,nv,pu,pv,_,k in ZOST:
    L=LAT.get((key,nu,nv,round(pu[0],2),round(pu[1],2),round(pv[0],2),round(pv[1],2)))
    if L and cum([pu,*L,pv])[-1]<ln*.85: E[k]=dp([pu,*L,pv],.0025);lat+=1
for k in E:
    P,n=bez(E[k])
    if n: E[k]=[E[k][0],*P[1:-1],E[k][-1]];szp+=n
print(key,'łatki',lat,'ślepe odnogi',szp)
print(key,'krótsze kawałki',pop,'nadal dziwne',len(ZOST));pickle.dump(ZOST,open(f'../dbg/zost_{key}.pkl','wb'))
print(key,'odcinki',len(E),round(time.time()-t00))
# --- równoległe jezdnie w jedną linię (jak w Warszawie)
CZ=.05
class Grid:
    def __init__(s):s.g=C.defaultdict(list)
    def add(s,a,b):
        if a==b:return
        n=max(1,int(D(a,b)/CZ*2));it=(a,b,math.atan2(b[1]-a[1],b[0]-a[0]))
        for c in {(int((a[0]+(b[0]-a[0])*i/n)//CZ),int((a[1]+(b[1]-a[1])*i/n)//CZ)) for i in range(n+1)}:s.g[c].append(it)
    def near(s,q):
        x,y=int(q[0]//CZ),int(q[1]//CZ)
        for i in(-1,0,1):
            for j in(-1,0,1):yield from s.g.get((x+i,y+j),())
def dense(P,st):
    o=[P[0]]
    for a,b in zip(P,P[1:]):
        n=max(1,math.ceil(D(a,b)/st));o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
    return o
def sharp(P):
    return sum(abs(math.remainder(math.atan2(c[1]-b[1],c[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi))>2.05 for a,b,c in zip(P,P[1:],P[2:]))
def calm(P):
    ch=True
    while ch:
        ch=False
        for i in range(1,len(P)-1):
            a,b,c=P[i-1:i+2]
            if min(D(a,b),D(b,c))<.03 and sharp([a,b,c]):P=P[:i]+P[i+1:];ch=True;break
    return P
can=Grid();RAD=.021;ST_=.01 if city else .02
if tram:
    for L in tram['E'].values():
        for a,b in zip(L,L[1:]):can.add(a,b)
for k in sorted(E,key=lambda k:-use[k]):
    P=dense(E[k],ST_);n=len(P);T=[None]*n
    for i in range(1,n-1):
        a=P[i-1];b=P[i+1];an=math.atan2(b[1]-a[1],b[0]-a[0]);best=(.034 if T[i-1] else RAD,None)
        for u,v,w in can.near(P[i]):
            if abs(math.sin(an-w))>.42:continue
            x,c,_=segd(P[i],u,v)
            if x<best[0]:best=(x,c)
        if best[1]:T[i]=(best[1][0]-P[i][0],best[1][1]-P[i][1])
    i=0;mn=8 if city else 4
    while i<n:
        if T[i] is None:i+=1;continue
        j=i
        while j<n and T[j] is not None:j+=1
        if j-i<(mn if i>3 and j<n-4 else 3) and n>8:T[i:j]=[None]*(j-i)
        i=j
    on=[i for i in range(n) if T[i]];S=[(0,0)]*n
    if on:
        for i in range(n):
            if T[i]:S[i]=T[i];continue
            z=bisect.bisect(on,i);l=on[z-1] if z else None;r=on[z] if z<len(on) else None;wl=max(0,1-(i-l)/4) if l is not None else 0;wr=max(0,1-(r-i)/4) if r is not None else 0
            if l is not None and r is not None and r-l<=8:f=(i-l)/(r-l);S[i]=(T[l][0]*(1-f)+T[r][0]*f,T[l][1]*(1-f)+T[r][1]*f)
            else:S[i]=tuple((T[l][q]*wl if wl else 0)+(T[r][q]*wr if wr else 0) for q in(0,1))
    Q=[P[0]]+[(p[0]+s[0],p[1]+s[1]) for p,s in zip(P[1:-1],S[1:-1])]+[P[-1]];Q=calm(dp(Q,.002 if city else .004));Q=E[k] if sharp(Q)>sharp(E[k]) else Q;E[k]=Q
    for a,b in zip(Q,Q[1:]):can.add(a,b)
cnt=C.Counter()
for (no,q,tm),c in runs.items():
    n=sum(bin(v).count('1') for v in c.values())/N
    for g in q: cnt[g]+=n
sp=sorted(((round(max(D(pos[s],snap[i]) for s in g),2),n) for i,(n,g) in enumerate(G)),reverse=True)[:3]
pickle.dump(dict(G=[(n,snap[i]) for i,(n,_) in enumerate(G)],E=E,runs={k:dict(v) for k,v in runs.items()},cnt=cnt,shared=shared,zone={g:{zid[s] for s in ss} for g,(n,ss) in enumerate(G)},ag=[a for a,_ in sorted(agid.items(),key=lambda x:x[1])],sub=agsub),open(f'{B}rev/out/{key}.pkl','wb'))
print(key,'GOTOWE',round(time.time()-t00),'s; linie',len({k[0] for k in runs}),'przyst',len(G),'wspólne z tramwajem',len(shared),'z',len(tram['G']) if tram else 0,'odcinki',len(E),'przebiegi',len(V),'odjazdy',sum(len(v) for v in runs.values()),'max jazda',max(max(k[2]) for k in runs),'dziwne',len(far),sorted(far)[::-1][:3],'bez drogi',len(bad),bad.most_common(3),'słupek daleko',sp)
