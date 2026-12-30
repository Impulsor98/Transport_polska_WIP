import json,glob,collections as C
from datetime import date,timedelta
from lancuch import gtfs
r=json.load(open('kut/1234_routes.json'))[0];L=dict(zip(r[::2],r[1::2]));K=json.load(open('kut/1234_kursy.json'));ST={};R=[];zle=0;n=C.Counter()
import re
for k,(l,dn,_) in K.items():
    try:d=json.load(open(f'kut/1234_k{k}.json'))
    except FileNotFoundError:n['brak']+=1;continue
    s=d[2][0]
    if len(d[1])!=len(s):zle+=1;continue
    q=[]
    for (i,t),x in zip(d[1],s):ST[str(x[0])]=(re.sub(r' \d\d$','',x[1]),x[4],x[3]);q.append((str(x[0]),t))
    assert all(a[1]<=b[1] for a,b in zip(q,q[1:]))
    for t in dn:R.append((L[l],t,q));n[t]+=1
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SW={date(2027,1,1),date(2027,1,6)}
typ=lambda d:'ND' if d in SW or d.weekday()==6 else 'SO' if d.weekday()==5 else 'FR' if d<=date(2026,12,31) or date(2027,1,18)<=d<=date(2027,1,29) else 'RO'
gtfs('../pks/z/kutno.zip','MZK Kutno','https://mzk.kutno.pl',R,ST,{t:[d for d in DNI if typ(d)==t] for t in('RO','FR','SO','ND')})
print(n,'niezgodne',zle,'słupki',len(ST),sorted({(v[1]<51.9)for v in ST.values()}),max(v[1] for v in ST.values()),min(v[1] for v in ST.values()))
