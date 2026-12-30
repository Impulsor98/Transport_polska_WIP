# ZKM Lębork: kursy z tabliczek (data-k = numer kursu), rodzaje dni i położenia ze stron przystanków
import re,html,glob,json,sys,collections as C
from datetime import date,timedelta
G=lambda f:open(f,errors='replace').read();cl=lambda c:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','|',re.sub(r'<script.*?</script>','',c,flags=re.S)))).strip()
POS={};DN={};NZW={}
for f in glob.glob('leb/rozklad-jazdy_przystanki_*.html'):
    t=G(f);m=re.search(r'"latitude":([\d.]+),"longitude":([\d.]+)',t);s=f[len('leb/rozklad-jazdy_przystanki_'):-5]
    if m:POS[s]=(float(m[1]),float(m[2]))
    m=re.search(r'"@type":"BusStop".*?"name":"([^"]+)"',t);NZW[s]=m and json.loads('"'+m[1]+'"')
    for j in re.findall(r'<script[^>]*json[^>]*>(\[\{"l".*?)</script>',t,re.S):
        for x in json.loads(j):
            k=x['u'].strip('/').split('/')[1:]
            for g in x['g']:
                for h in g['d']:DN.setdefault((k[0],k[1],h),set()).update(g['t'])
# strona linii: kolejność i czasy, dla dojazdu do przystanku końcowego
TR=C.defaultdict(list);KIER={}
for f in glob.glob('leb/rozklad-jazdy_linia-*.html'):
    l=re.search(r'linia-\w+?(?=\.html$)',f)
    if not l:continue
    for c in re.split(r'<section id="dir-\d',G(f))[1:]:
        c=c.split('</section>')[0];k=html.unescape(re.search(r'<h2[^>]*>\s*(?:Kierunek )?([^<]+?)\s*</h2>',c)[1])
        P=[]
        for x in c.split('<li class="zk-route-stop')[1:]:
            u=re.search(r'href="/rozklad-jazdy/linia-\w+/([\w-]+)/"',x);n=re.search(r'<span>([^<]+)</span>',x[x.find('gap-x-2'):]);m=re.search(r'zk-time[^>]*>\s*\+?(\d+) min',x)
            if u:P.append((u[1],html.unescape(n[1]),int(m[1]) if m else None));KIER.setdefault((l[0],u[1]),k)
        TR[l[0]].append((k,P))
Z=C.defaultdict(list);OB=C.Counter()
SEK={'Dni powszednie':'AB','Dni powszednie w dni nauki szkolnej':'A','Dni powszednie w ferie i wakacje':'B','Dni powszednie i Sylwester (31.12)':'ABY','Soboty':'S','Niedziele':'N','Sylwester (31.12)':'Y'};DO={}
for f in glob.glob('leb/rozklad-jazdy_linia-*_*.html'):
    t=G(f);l,s=re.search(r'_(linia-\w+?)_(.+)\.html',f).groups()
    kc=re.search(r'kierunek\s*<strong[^>]*>([^<]+)',t);kc=html.unescape(kc[1]).strip() if kc else KIER.get((l,s))
    p=re.split(r'<h3[^>]*>\s*([^<]+?)\s*</h3>',t)
    for h,b in zip(p[1::2],p[2::2]):
        h=html.unescape(h)
        if h not in SEK:OB[h]+=1;continue
        for m,k,r in re.findall(r'data-m="(\d\d:\d\d)" data-k="(\d+)"([^>]*)>',b):
            q=re.search('data-to="([^"]+)"',r)
            for d in SEK[h]:Z[k,d].append((int(m[:2])*60+int(m[3:]),l,s,m));DO.setdefault(k,set()).add(html.unescape(q[1]) if q else kc)
if __name__=='__main__':
    from lancuch import gtfs
    ROZ=C.Counter();ST={};R=[];st=C.Counter();bez=set()
    for (k,d),v in Z.items():
        v=sorted(set(v));l=v[0][1];q=[(s,t) for t,_,s,_ in v];o=[x for x in DO[k] if x]
        if len(o)!=1:st['różne cele']+=1;ROZ[tuple(o)]+=1
        o=['Os. Roszarnicze' if x.startswith('Trasa okrężna') else x for x in o];cel=C.Counter(o).most_common(1)[0][0] if o else None;w=None
        for kk,P in TR[l]:
            I=[p[0] for p in P]
            if q[-1][0] in I and any(p[1]==cel for p in P):
                a=P[I.index(q[-1][0])];b=next(p for p in P[::-1] if p[1]==cel);w=(a,b);break
        if w and w[0][0]!=w[1][0]:
            a,b=w;dt=b[2]-a[2] if a[2] is not None and b[2] is not None and 0<b[2]-a[2]<9 else 1;st['dojazd '+str(dt)]+=1;q.append((b[0],q[-1][1]+dt))
        elif not w and any(n==cel for n in NZW.values()): # cel bez tabliczki na tej linii: położenie zespołu, czas z odległości
            z=next(z for z,n in NZW.items() if n==cel);a=POS[re.sub(r'-\d\d$','',q[-1][0])];b=POS[z];km=((a[0]-b[0])*111.3)**2+((a[1]-b[1])*64.6)**2;q.append((z+'-00',q[-1][1]+max(1,round(km**.5*3.5))));st['cel z nazwy']+=1
        elif not w:st['bez celu']+=1;bez.add((l,cel,q[-1][0]))
        if len(q)<3:st['krótkie']+=1;continue
        for s,_ in q:
            z=re.sub(r'-\d\d$','',s)
            if z not in POS:print('brak pozycji',s);continue
            ST[s]=(NZW[z],*POS[z])
        R.append((l[6:],d,q));st[d]+=1
    print(ROZ.most_common(5),st,list(bez)[:9],len(ST),len(TR))
    DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SW={date(2027,1,1),date(2027,1,6)};SY=date(2026,12,31)
    typ=lambda d:'' if d in SW else 'Y' if d==SY else 'N' if d.weekday()==6 else 'S' if d.weekday()==5 else 'B' if d<SY else 'A'
    gtfs('../pks/z/lebork.zip','ZKM Lębork','https://zkm.lebork.pl',R,ST,{t:[d for d in DNI if typ(d)==t] for t in 'ABSNY'})
    for r in R[::60]:print(r[0],r[1],[(ST[s][0],t) for s,t in r[2]][::4],ST[r[2][-1][0]][0])
