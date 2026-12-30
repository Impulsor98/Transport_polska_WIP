# Chełmskie Linie Autobusowe: GTFS z przebiegu każdego kursu
import json,re,collections as C
from datetime import date,timedelta
from lancuch import gtfs
r=json.load(open('che/1151_routes.json'))[0];L=dict(zip(r[::2],r[1::2]));K=json.load(open('che/1151_kursy.json'));ST={};R=[];n=C.Counter()
for k,(l,dn,_) in K.items():
    if dn==['1L']:continue # rozkład tylko na 1 listopada
    try:d=json.load(open(f'che/1151_k{k}.json'))
    except FileNotFoundError:n['brak']+=1;continue
    s=d[2][0]
    if len(d[1])!=len(s):n['niezgodne']+=1;continue
    q=[]
    for (i,t),x in zip(d[1],s):ST[str(x[0])]=(re.sub(r'\s+\d\d$','',x[1]),x[4],x[3]);q.append((str(x[0]),t))
    assert all(a[1]<=b[1] for a,b in zip(q,q[1:]))
    for t in dn:
        if t=='1L':continue
        R.append((L[l],t.strip(),q));n[t]+=1
        if t=='PW' and q[0][1]<1080:R.append((L[l],'Y',q)) # Sylwester: osobnego rozkładu nie dało się odczytać, więc tylko odjazdy do 18:00
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SW={date(2027,1,1),date(2027,1,6)};SY=date(2026,12,31)
typ=lambda d:'N' if d in SW or d.weekday()==6 else 'S' if d.weekday()==5 else 'Y' if d==SY else 'PW' if d<SY else 'P'
gtfs('../pks/z/chelm.zip','Chełmskie Linie Autobusowe','https://www.cla.net.pl',R,ST,{t:[d for d in DNI if typ(d)==t] for t in('P','PW','S','N','Y')})
print(n,len(R),len(ST),min(v[1] for v in ST.values()),max(v[1] for v in ST.values()),min(v[2] for v in ST.values()),max(v[2] for v in ST.values()))
