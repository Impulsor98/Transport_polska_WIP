import re,json,html,math,os,collections as C
from datetime import date,timedelta
from lancuch import *
rd=lambda f:open(f,encoding='utf-8',errors='replace').read();cl=lambda c:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',c))).strip()
P={k:(re.sub(r'\s+',' ',v['opis']).strip(),float(v['xx']),float(v['yy'])) for k,v in json.load(open('swi/przystanki.json')).items()}
import swi_poz as Z
OS={'598':'Świdnica B. Krzywosutego','463':'Świdnica Jałowcowa/Jarzębinowa','464':'Świdnica Jałowcowa/Jarzębinowa','545':'Andersa Żłobek','531':'Rzeźnicza','467':'Świdnica Zielona','626':'Świdnica Zielona','618':'Burkatów','619':'Burkatów','218':'Łażany','398':'Łażany','534':'Szczepanów','532':'Krasków','622':'Krasków','533':'Gola Świdnicka','543':'Modliszów','611':'Świdnica Gdyńska','613':'Świdnica Gdyńska','419':'Świdnica Kościelna','584':'Bystrzyca Górna Justynka','585':'Bystrzyca Górna'}
os_={t[2]:t[:2] for v in Z.O.values() for t in v};JAWNE={'574':(50.8434,16.4826),'607':(50.8615,16.4702),'608':(50.8615,16.4702),'509':(50.8785,16.5798),'462':(50.8779,16.5839)}
SRODEK=set();NIEZN=set()
for k,v in Z.P.items():
    if Z.ok(v):continue
    n=P[k][0]
    if k in JAWNE:q=JAWNE[k]
    elif k in OS:q=os_[OS[k]]
    else:
        w=Z.nz(re.split(r'[-,/]| I',n)[0]);q=Z.W.get(w) if not re.search(r'WSSE|cmentarz|Cmentarz|Wiśniowa',n) else None
        if q:SRODEK.add(k)
        else:NIEZN.add(k);q=(0,0)
    P[k]=(re.sub(r' */ *(skrzyżowanie|pętla|centrum)',r', \1',n),*q)
print('środek wsi',len(SRODEK),'z kolejności na trasie',len(NIEZN))
xy=lambda i:(P[i][2]*68.54,P[i][1]*111.32);t=rd('swi.html');Q=re.split(r'<div[^>]*id="T(\d+)"',t)
TYP={'POWSZEDNIE':'N','DNI POWSZEDNIE WAKACYJNO FERYJNE':'F','SOBOTY':'S','NIEDZIELE i ŚWIĘTA':'D'}
def tab(s,l):
    b=rd(f'swi/{s}_{l}.html');i=b.find('rozklad-tabelka');o={}
    for x in re.findall(r'<table.*?</table>',b[i:],re.S)[:4]:
        d=TYP[cl(re.search(r'Odjazdy w dni: ([^<]*)',x)[1])];h=[int(v) for v in re.findall(r'<th scope="col">(\d+)',x)];c=re.findall(r'<td>(.*?)</td>',x,re.S);assert len(h)==len(c),(s,l,len(h),len(c))
        o[d]=[(H*60+int(m[1]),m[2]) for H,y in zip(h,c) for z in re.split(r'<br\s*/?>',y) if (m:=re.match(r'(\d\d)([A-Z]*)$',re.sub(r'\s','',cl(z))))]
    return o
R=[];st_=C.Counter();krot=C.Counter();bez=set()
import glob,sys
WST=set()
def tnij(k): # przerwa ponad 19 minut z pominięciem przystanków to dwa różne kursy
    o=[[k[0]]]
    for a,b in zip(k,k[1:]):
        if b[1]-a[1]>19 and b[0]-a[0]>1:o.append([])
        o[-1].append(b)
    return o
ALI=[('mrowiny, ul. wojska polskiego 2b','mrowiny i'),('mrowiny, ul. wojska polskiego 18','mrowiny ii'),('mrowiny, ul. wojska polskiego 37','mrowiny ii'),('mrowiny, ul. wojska polskiego 5','mrowiny i'),('mrowiny, ul. szkolna 6','mrowiny iii szkolna'),('przyłęgów 40','przyłęgów i'),('przyłęgów 31','przyłęgów ii'),('przyłęgów /skrzyżowanie','przyłęgów iii'),('mikoszowa 31','mikoszowa ii'),('łażany, ul. strzegomska 28','łażany ii'),('cmentarz a. radzieckiej','cmentarz armii radzieckiej'),('buków, ul. lipowa 17','buków'),('imbramowice, ul. stalowa 1','imbramowice'),('marciniwiczki','marcinowiczki'),('zastróże','zastruże'),('łukasińskego','łukasińskiego')]
def ali(n):
    for a,b in ALI:n=n.replace(a,b)
    return n
nz=lambda n:re.sub(r'[^a-ząćęłńóśźż0-9]','',re.sub(r'\bul\.?|/ ?k\. ?\S+|centrum$|/pętla|(?<=[a-ząćęłńóśźż]) \d+$','',ali(n.lower())).replace('skrzyżowanie',''))
def kolej(l):
    """kierunki linii: lista [(nazwa, przystanki w kolejności jazdy, przystanek końcowy)] ze schematów na tablicach"""
    b=next(b.split('id="M')[0] for x,b in zip(Q[1::2],Q[2::2]) if x==l);w_tab=list(dict.fromkeys(re.findall(r'/rozklad/(\d+)/',b)));ids=[f.split('/')[1].split('_')[0] for f in sorted(glob.glob(f'swi/*_{l}.html'))]
    ids=[i for i in ids if i in P];ids.sort(key=lambda i:w_tab.index(i) if i in w_tab else 999);nm=C.defaultdict(list)
    for i in ids:nm[nz(P[i][0])].append(i)
    li=C.defaultdict(list)
    for i in ids:
        h=rd(f'swi/{i}_{l}.html');e=h.find('rozklad-tabelka');a=h.rfind('PRZYSTANEK',0,e);k=re.search(r'KIERUNEK:([^<]*)',h[a:e]);k=k[1].strip() if k else ''
        li[k,tuple(cl(x) for x in re.findall(r'<li[^>]*>\s*<a><span>(.*?)</span>',h[a:e],re.S))].append(i)
    X=[]
    for (k,L),ii in li.items():
        o=[];p=0;L=list(L)
        while p<len(L):
            j=nz(L[p]+L[p+1]) if p+1<len(L) else ''
            if j in nm:n=j;p+=2;kn=L[p-2]+' - '+L[p-1]
            else:n=nz(L[p]);p+=1;kn=L[p-1]
            if not(o and o[-1]==n):o.append(n)
        X.append([k,o,set(ii),kn])
    G=[]
    for k,o,ii,kn in sorted(X,key=lambda x:-len(x[1])):
        pr={(a,b) for n,a in enumerate(o) for b in o[n+1:]}
        g=next((g for g in G if len(pr&g['pr'])>len({(b,a) for a,b in pr}&g['pr']) or g['ii']&ii),None)
        if not g:g=dict(k=k,pr=set(),o=[],ii=set());G.append(g);
        g['o'].append(o);g['ii']|=ii;g['pr']|=pr
    W=[]
    for g in G:
        # scalanie wariantów: kolejne listy wstawiane za ostatnim wspólnym przystankiem
        M=[]
        for o in g['o']:
            cn=C.Counter();o=[(n,cn.update([n]) or cn[n]) for n in o];p=0
            for n in o:
                if n in M:p=max(p,M.index(n)+1) if M.index(n)+1>=p else p
                else:M.insert(p,n);p+=1
        S=[]
        for n,c in M:
            v=[i for i in nm.get(n,[]) if i in g['ii']];wiel=max(o.count(n) for o in g['o'])
            S+=(v[c-1:c] if c<wiel else v[c-1:]) if wiel>1 else v
        kn={}
        for o in g['o']:
            x=[(n,i) for n in o[-4:-1] for i in nm.get(n,[]) if i in S]
            if x and o[-1] not in [n for n,_ in x]:
                for i in [i for n,i in x if n==x[-1][0]]:kn.setdefault(i,o[-1])
        for i in g['ii']-set(S): # słupek, którego schemat nie wymienia: tam, gdzie najmniej wydłuża trasę
            if Z.ok(Z.P[i]) and len(S)>1:
                n=min(range(1,len(S)),key=lambda n:sum(math.dist(xy(a),xy(b)) for a,b in((S[n-1],i),(i,S[n])))-math.dist(xy(S[n-1]),xy(S[n])) if P[S[n-1]][1] and P[S[n]][1] else 1e9);S.insert(n,i);WST.add((l,i))
        W.append((g['k'],S,kn))
    return W
TR={l:kolej(l) for l in Q[1::2]}
# położenie z kolejności na trasie: między najbliższymi znanymi sąsiadami; kilka przystanków jednej wsi rozstawiamy wzdłuż trasy
for _,S,_ in [w for W in TR.values() for w in W]:
    for n,i in enumerate(S):
        if i in NIEZN and P[i][1]==0:
            a=next((m for m in range(n-1,-1,-1) if P[S[m]][1]),None);b=next((m for m in range(n+1,len(S)) if P[S[m]][1]),None)
            if a is None or b is None:a=b=a if b is None else b;f=0
            else:f=(n-a)/(b-a)
            P[i]=(P[i][0],*[round(P[S[a]][z]*(1-f)+P[S[b]][z]*f,5) for z in(1,2)])
for _,S,_ in [w for W in TR.values() for w in W]:
    n=0
    while n<len(S):
        m=n
        while m+1<len(S) and S[m+1] in SRODEK and S[n] in SRODEK and P[S[m+1]][1:]==P[S[n]][1:]:m+=1
        if m>n and 0<n and m<len(S)-1:
            a,b=xy(S[n-1]),xy(S[m+1]);L=math.dist(a,b) or 1;c=xy(S[n])
            for q in range(n,m+1):
                o=(q-(n+m)/2)*.45;P[S[q]]=(P[S[q]][0],round((c[1]+(b[1]-a[1])/L*o)/111.32,5),round((c[0]+(b[0]-a[0])/L*o)/68.54,5));SRODEK.discard(S[q])
        n=m+1
for l in TR:
    a={f.split('/')[1].split('_')[0] for f in glob.glob(f'swi/*_{l}.html')}-{i for w in TR[l] for i in w[1]}
    if a:print('poza kolejnością',l,[(i,P[i][0]) for i in a if i in P])
print('nadal bez położenia',[P[i][0] for i in NIEZN if not P[i][1]])
for l in TR:
    for ki,S,kn in TR[l]:
        def cz(S):
            B=[tab(s,l) for s in S];E=[0]
            for a,c in zip(S,S[1:]):E.append(E[-1]+max(.7,math.dist(xy(a),xy(c))*1.3/(26 if math.dist(xy(a),xy(c))<1.5 else 42)*60+.2))
            return B,E
        def kr(S):B,E=cz(S);return sum(len(z)<3 for d in 'NS' for z in lancuchy([x.get(d,[]) for x in B],E)[0])
        for i in [i for i in S if (l,i) in WST]: # dopisany słupek zostaje tylko wtedy, gdy jego godziny pasują do kursów
            if kr(S)>kr([x for x in S if x!=i]):S.remove(i);print('bez słupka',l,P[i][0])
        B,E=cz(S)
        KO={}
        for a,n in kn.items():
            c=min((p for p in P if nz(P[p][0])==n and p!=a),key=lambda p:math.dist(xy(p),xy(a)),default=None)
            if c and math.dist(xy(c),xy(a))<5:KO[a]=c
            else:print('brak końca',l,ki,P[a][0],'→',n,c and round(math.dist(xy(c),xy(a)),1))
        for d in 'NFSD':
            K,F=lancuchy([x.get(d,[]) for x in B],E)
            K=[z for k in K for z in tnij(k)]
            for z in K:
                st_['odjazdy']+=len(z)
                if len(z)<3:st_['krótkie']+=len(z);krot[l,ki[:14],d]+=1;continue
                q=[(S[j],m) for j,m,_ in z]
                kon=KO.get(q[-1][0])
                if kon:q.append((kon,q[-1][1]+max(1,round(math.dist(xy(kon),xy(q[-1][0]))*1.3/28*60))))
                R.append((l,d,q));st_['kursy']+=1;st_['luki']+=sum(b[0]-a[0]>1 for a,b in zip(z,z[1:]));v=[math.dist(xy(a[0]),xy(b[0]))/max(.5,b[1]-a[1])*60 for a,b in zip(q,q[1:])];st_['szybko']+=sum(x>85 for x in v)
        0
print(st_,'bez położenia',bez);print(krot.most_common(25))
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SW={date(2027,1,1),date(2027,1,6)}
typ=lambda d:'D' if d in SW or d.weekday()==6 else 'S' if d.weekday()==5 else 'F' if d<=date(2026,12,31) or date(2027,1,18)<=d<=date(2027,1,29) else 'N'
gtfs('../pks/z/swidnica.zip','MPK Świdnica','https://mpk.swidnica.pl',R,P,{k:[d for d in DNI if typ(d)==k] for k in 'NFSD'})
