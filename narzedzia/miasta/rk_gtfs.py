# rozklad.com: tabliczki → kursy; rk_gtfs.py cho|osw
import re,sys,json,html,glob,math,os,collections as C
from datetime import date,timedelta
from lancuch import *
D=sys.argv[1];G=lambda f:open(f,errors='replace').read();cl=lambda c:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',c))).strip()
P={};BN=C.defaultdict(list);nz=lambda n:re.sub(r'[^a-ząćęłńóśźż0-9]','',n.lower())
for a in json.load(open(D+'_poz.json')):
    n=re.sub('&(?=[ńĄ-ż])','',html.unescape(a['Nazwa']));P[a['ID']]=(n,float(a['Lat']),float(a['Lng']));BN[nz(n)].append(a['ID'])
xy=lambda i:(P[i][2]*68.54,P[i][1]*111.32)
DNI_={'Roboczy':'W','Soboty':'S','Sobota':'S'};LEG=C.defaultdict(dict);bad=C.Counter()
def tab(l,s):
    f=f'{D}/t_{l}_{s}.html'
    if not os.path.exists(f):bad['brak']+=1;return {},[],''
    t=re.sub(r'<!--.*?-->|<script.*?</script>','',G(f),flags=re.S);o={};k=re.search(r'Kierunek:\s*<span[^>]*>(.*?)</span>',t,re.S);k=cl(k[1]) if k else ''
    p=re.split(r'<button[^>]*schowaj[^>]*>(.*?)</button>',t,flags=re.S);tr=[]
    for h,b in zip(p[1::2],p[2::2]):
        h=cl(h);x=re.sub(r'(\| ?)+','|',re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','|',b))))
        if h.startswith('min'):tr=[(int(m),n.strip()) for m,n in re.findall(r'(\d+)\|- ([^|]+)',x)];continue
        if h.startswith('Legenda'):
            m=re.search(r'Legenda: ?(.*?)\|',x)
            for z in (m[1].split(' / ') if m else []):
                q=re.match(r'(?:/ )?(\S)- ?(.+)',z.strip())
                if q:LEG[l,k][q[1]]=q[2].strip()
            continue
        d=DNI_.get(h,'N' if h.startswith('Niedziel') else None)
        if not d:bad['dzień '+h]+=1;continue
        o[d]=[]
        for H,y in re.findall(r'<span class="godz[^>]*>(\d+)</span>(.*?)</li>',b,re.S):
            for z in cl(y).split('.'):
                m=re.fullmatch(r'(\d\d)(\D*)',z.strip())
                if m:o[d].append((int(H)*60+int(m[1])+1440*(int(H)<3),m[2]))
                elif z.strip():bad['godz '+z.strip()[:12]]+=1
    return o,tr,k
NAZW={};PRZ=set()
LIN=[u.replace('/','-') for u in dict.fromkeys(re.findall(r'IDLinii=([^#"&]+)#linie',G(D+'/linie.html')))]
KR=[]
for l in LIN:
    t=G(f'{D}/l_{l}.html')
    for c in re.split(r'class="accordion-header"',t)[1:]:
        k=re.search(r'Kierunek: ([^<]+?)\s*<',c);S=re.findall(r"getroz4\('([^']+)'",c)
        for i,n in re.findall(r'<a id="([^"]+)".*?<i class="bi[^>]*> ?([^<]+)</i>',c,re.S):
            if i not in P:
                n=re.sub('&(?=[ńĄ-ż])','',html.unescape(n)).strip();NAZW[i]=n;m=BN.get(nz(n)) or [a for a in P if a[:3]==i[:3]] or [a for v,x in BN.items() if v.startswith(re.sub(r'(x0+|[abcd]\d?)$','',nz(n))) for a in x]
                if m:P[i]=(n,*P[m[0]][1:])
                else:bad['bez położenia '+n]+=1
        for n,i in enumerate(S):
            if i not in P and i in NAZW and 0<n<len(S)-1:
                a=next((S[m] for m in range(n-1,-1,-1) if S[m] in P),None);b=next((S[m] for m in range(n+1,len(S)) if S[m] in P),None)
                if a and b:P[i]=(NAZW[i],*[round((P[a][z]+P[b][z])/2,5) for z in(1,2)]);PRZ.add(NAZW[i])
        S=[i for i in S if i in P]
        if S:KR.append((l,html.unescape(k[1]).strip() if k else '',S))

def czasy(S,T):
    """przewidywane minuty od początku: z list „minuta, przystanek” na tablicach, a gdzie ich brak, z odległości"""
    E=[0];pas=0
    for a,b,t in zip(S,S[1:],T):
        n=nz(P[b][0]);v=[m for m,x in t[1] if nz(x)==n];d=math.dist(xy(a),xy(b));o=max(.7,d*1.3/(26 if d<1.5 else 42)*60+.2);g=v[0] if v and v[0]<=o*2+4 else None;pas+=g is not None;E.append(E[-1]+(g if g else o))
    return E,pas
SZK=re.compile(r'(?i)dni nauki|dni szkolne|okresie szkolnym|przewóz szkolny');FER=re.compile(r'(?i)ferie|wakac|wolne od')
R=[];st_=C.Counter();krot=C.Counter();KONC=C.Counter();PR=[]
for l,k,S in KR:
    T=[tab(l,s) for s in S];E,pas=czasy(S,T);lg=LEG
    leg={}
    for t in T:leg.update(LEG[l,t[2]])
    for d in 'WSN':
        for typ in ('A','B') if d=='W' else (d,):
            def ok(li):
                for c in li: # oznaczenie z obiema częściami („w szkolne do X, w wakacje do Y”) dotyczy obu rodzajów dni
                    o=leg.get(c,'');a,b=bool(SZK.search(o)),bool(FER.search(o))
                    if 'wrzesień' in o or (a!=b and typ==('B' if a else 'A')):return False
                return True
            K,_=lancuchy([[x for x in t[0].get(d,[]) if ok(x[1])] for t in T],E)
            for z in K:
                st_['odjazdy']+=len(z)
                if len(z)<3:st_['krótkie']+=len(z);krot[l,k[:12],typ]+=1;continue
                q=[(S[j],m) for j,m,_ in z];st_['kursy']+=1;st_['luki']+=sum(b[0]-a[0]>1 for a,b in zip(z,z[1:]));v=[math.dist(xy(a[0]),xy(b[0]))/max(.5,b[1]-a[1])*60 for a,b in zip(q,q[1:])];st_['szybko']+=sum(x>85 for x in v);st_['przerwa']+=sum(b[1]-a[1]>15 for a,b in zip(q,q[1:]));KONC[l,k,P[q[-1][0]][0]]+=1
                R.append((l.strip('_'),typ,q));PR.append((l,k,typ,''.join(sorted(set(''.join(x[2] for x in z)))),q))
print(st_,bad.most_common(12));print(krot.most_common(12))
if len(sys.argv)>2:
    print(KONC.most_common(40))
    for r in PR[::max(1,len(PR)//12)]:print(*r[:4],[(P[i][0],f'{t//60}:{t%60:02}') for i,t in r[4]][::4],P[r[4][-1][0]][0])
    print('w przybliżeniu',sorted(PRZ))
if D=='osw' and len(sys.argv)<3:
    DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SW={date(2027,1,1),date(2027,1,6)}
    typ=lambda d:'N' if d in SW or d.weekday()==6 else 'S' if d.weekday()==5 else 'B' if d<=date(2026,12,31) else 'A'
    ST={i:(re.sub(r' n\.ż\.$','',re.sub(r'\s+',' ',v[0])).strip(),v[1],v[2]) for i,v in P.items()}
    gtfs('../pks/z/ostrow.zip','MZK Ostrów Wielkopolski','https://rozklad.com/maps/index.php?IDKlienta=OSTROW_MZK',R,ST,{t:[d for d in DNI if typ(d)==t] for t in 'ABSN'})
