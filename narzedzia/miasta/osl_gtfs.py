# MZK Ostrołęka: GTFS; komunikaty z 22 i 29.12.2026 (linia 28 do 31.12, zamknięta ul. Kościuszki w Rzekuniu 31.12 i 1.01)
from osl_kursy import *
from datetime import date,timedelta
from lancuch import gtfs
DNI=[date(2026,12,28)+timedelta(i) for i in range(35)];SY,NR_=date(2026,12,31),date(2027,1,1);R=[]
typ=lambda d:'Y' if d==SY else 'Z' if d==NR_ else 'N' if d.weekday()==6 or d==date(2027,1,6) else 'S' if d.weekday()==5 else 'V' if d<SY else 'W'
ZAM=re.compile('Rzekuń (Kościół 02|Szkolna 02|Mazowiecka 0[12])');P={}
for k,q in K.items():
    l=LIN[q['r']];s=[(i,t) for t,i in q['s']]
    for _,i in q['s']:P[i]=(re.sub(r'\s+\d\d( NŻ)?\.?$','',ST[i][0]).strip(),ST[i][2],ST[i][1])
    c=[x for x in s if not ZAM.match(ST[x[0]][0])]
    if q['d']=='W':
        R.append((l,'V',s));R.append((l,'Y',c))
        if l!='28':R.append((l,'W',s))
    elif l!='28':
        R.append((l,q['d'],s))
        if q['d']=='N':R.append((l,'Z',c))
gtfs('../pks/z/ostroleka.zip','MZK Ostrołęka','https://mzk.ostroleka.pl',R,P,{t:[d for d in DNI if typ(d)==t] for t in 'VYZNSW'})
print(len(R),C.Counter(r[1] for r in R),min(v[1] for v in P.values()),max(v[1] for v in P.values()),min(v[2] for v in P.values()),max(v[2] for v in P.values()),list(P.items())[:3])
