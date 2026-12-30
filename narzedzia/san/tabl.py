# tablice przystankowe → {tablica: {(dni, linia, cel): [(minuta, znaki)]}}
import json,re,collections as C
T=json.load(open('tab.json'))
def cel(h):
    h=re.sub(r'\s','',h).upper()[-24:]
    for w,c in(('ZAJEZ','ZAJ'),('MOKOSZ','MOK'),('UKAWSKI','MOK'),('PIASKI','PIA'),('STROWEK','OST'),('TROWEK','OST'),('TRWEK','OST'),('WIEL','WIE'),('BLONIE','BLO'),('BTONIE','BLO'),('TKOWC','BLO'),('TOWCOW','BLO'),('CHWA','CHW'),('AUTOBUS','DWA'),('SZPITAL','SZP'),('HUTA','HSO'),('HUA','HSO'),('SZK','HSO')):
        if w in h: return c
def czas(gl,oc=None):
    a=re.findall(r'(\d{1,2})[.,](\d\d)([^\d,.]*?)(?=[,.\s;，]|$)',gl);o=[]
    b={}
    for h,m,z in re.findall(r'(\d{1,2})[.,](\d\d)([^\d,.\s]*|0)(?=[,.\s;，]|$)',(oc or '').replace(' ','')): b[int(h)*60+int(m)]='o' if z=='0' else z
    for h,m,z in a:
        t=int(h)*60+int(m);o.append((t,''.join(sorted(set(b.get(t,'') if '?' in z else z)))))
    return o
R={}
for k,rows in T.items():
    d=ln=c=None;h='';R[k]=C.defaultdict(list);nowa=False
    for r in rows:
        if r[1]=='dni': d=r[2];h='';continue
        if r[1]=='txt' and not(len(r)>3 and len(re.findall(r'\d',r[3]))>2):
            if re.search('egenda',r[2]): break
            if nowa: h='';nowa=False
            m=re.match(r'\s*([1-6])',r[2])
            if m: ln=m[1]
            h+=' '+r[2];c=cel(h) or c
            if re.search('ZAJEZ',r[2]): c='ZAJ'
            continue
        nowa=True;gl=r[2] if r[1]=='godz' else r[3];oc=None if r[1]=='godz' else r[2]
        for D in d or '?': R[k][D,ln,c]+=czas(gl,oc)
P=lambda s:czas(s)
q=R[next(k for k in R if k.startswith('029'))]
for x in list(q):
    if x[0]=='W' : del q[x]
