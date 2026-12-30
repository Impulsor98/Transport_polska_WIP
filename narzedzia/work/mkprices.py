from area import *
from prices import band
import json,re
B=band;raw=lambda f:open('../cen/'+f).read()
def after(f,mark,nth=-1):
    t=raw(f);p=[m.start() for m in re.finditer(re.escape(mark),t)];o=B(f,a=p[nth]+len(mark));return o
def ic(f):
    o=[(40,None)]
    for a,c,_ in re.findall(r'^\s*(do 40|\d{4}\S\d+)\s+(\d+,\d\d)\s+(\d+,\d\d)',raw(f),re.M):
        v=float(c.replace(',','.'))
        if a=='do 40': o=[(40,v)];continue
        lo=int(a[:4]);d=a[5:];hi=next(int(d[:k]) for k in range(1,len(d)+1) if int(d[:k])>lo);assert lo<=o[-1][0]+1<=hi,(a,o[-1]);o.append((hi,v))
    return o
def two(): # druga kolumna tabeli PolRegio: interREGIO
    t=raw('pr.txt');t=t[t.index('interREGIO, superREGIO     3'):];o=[]
    for l in t.split('\n'):
        m=re.findall(r'(?:do (\d+)|\d+ - (\d+))\s+(\d+,\d\d)',l)
        if len(m)==2 and not(o and int(m[1][0] or m[1][1])<=o[-1][0]): o.append((int(m[1][0] or m[1][1]),float(m[1][2].replace(',','.'))))
        if len(o)==23: break
    return o
def kml():
    t=raw('kml2.txt');t=t[t.rindex('TABELA NR 1 '):];t=t[:t.index('TABELA NR 2 ')];o=[(int(a or b),float(c.replace(',','.'))) for a,b,c in re.findall(r'(?:do (\d+)|\d+-(\d+))\s+(\d+,\d\d)',t)];return sorted(o)
T={'IC':ic('ic.txt'),'ICp':ic('promo.txt'),'IR':two(),'PR':B('pr.txt',a='interREGIO, superREGIO     3'),'KD':B('kd.txt',a='Opłaty za bilety jednorazowe według Taryfy Podstawowej\n'),'KW':B('kw1.txt'),'KWw':B('kw2.txt'),'WB':B('wb.txt',a='Tabela Nr 1 - I poziom'),'KM':B('km.txt'),'POM':B('pom2.txt'),'MAL':B('mal.txt',a='Załącznik Nr 3\n'),'PODK':B('p1.txt'),'KUJ':B('ar1.txt'),'KML':kml(),
 'LKA':after('lka3.txt','Tabela 1 Opłaty za bilety jednorazowe normalne dla'),'LKAl':after('lka3.txt','Tabela 25. Opłaty za bilety jednorazowe normalne'),'LS':after('lka3.txt','Tabela 2. Opłaty za bilety jednorazowe normalne'),'LSl':after('lka3.txt','Tabela 26. Opłaty za bilety jednorazowe normalne'),
 'LOT':[(25,24.0)]+[(int(a),float(b.replace(',','.'))) for a,b in re.findall(r'\d+-(\d+)\s+(\d\d,\d\d)',raw('mal.txt')[raw('mal.txt').index('wszystkie\n'):][:1800])]}
T['LOT']=[x for i,x in enumerate(T['LOT']) if i==0 or x[0]>max(y[0] for y in T['LOT'][:i])]
def sq(o):
    r=[]
    for h,v in o:
        if r and r[-1][1]==v: r[-1][0]=h
        else: r.append([h,v])
    return [x for y in r for x in y]
T['LS']=T['IR']
for k,o in T.items():
    assert all(a[0]<b[0] for a,b in zip(o,o[1:])),k;mono=all(a[1]<=b[1] for a,b in zip(o,o[1:]));print(k,len(o),o[0],o[len(o)//2],o[-1],'' if mono else 'NIEMONOTONICZNA')
base,promo=json.load(open('../cen/rel.json'))
names=sorted({x for r in base+promo for x in r[1:3]}|{y for r in base for y in r[3].split(', ') if y});I={n:i for i,n in enumerate(names)}
R={}
for c in('EIC','EIP'):
    d={}
    for q,a,b,via,v in base:
        if q==c: k=sorted((I[a],I[b]));d.setdefault(f'{k[0]},{k[1]}',[]).append([v]+[I[y] for y in via.split(', ') if y])
    pr={}
    for q,a,b,via,v in promo:
        if q==c: k=sorted((I[a],I[b]));k=f'{k[0]},{k[1]}';pr[k]=min(v,pr.get(k,1e9))
    R[c]=d;R[c+'p']=pr
rm=lambda S,f:{i for i in S if not f(i)}
pom=rm(POM,lambda i:ST[i][0] not in('Szlachta','Silno','Gardeja','Smętowo') and ((LL(i)[1]<53.72 and 17.72<LL(i)[0]<18.85) or (LL(i)[1]<53.6 and LL(i)[0]>=18.4)))|{i for i in served({'PR','SKMT'}) if 16.8<LL(i)[0]<18.9 and LL(i)[1]>54.2}
mal=rm(MAL,lambda i:ST[i][0].startswith(('Sosnowiec','Dąbrowa Górnicza')))|{N[x] for x in('Katowice','Katowice Szopienice Południowe','Katowice Zawodzie','Kraków Przylasek')}
pr=served({'PR','KML','SKMT','AR'});out=lambda S:sorted(S&pr)
A={'POM':out(pom),'MAL':out(mal),'PODK':out(PODK|{N[x] for x in 'Rudnik nad Sanem,Rudna Wielka,Ropczyce Witkowice,Sędziszów Małopolski Wschodni,Nowa Sarzyna Kolonia,Głogów Małopolski Południowy,Majdan Królewski Podlasek,Rogóżno koło Łańcuta,Rogoźnica koło Rzeszowa'.split(',')}),'KUJ':out(KUJ),'KUA':out(KUA-pom)};print({k:len(v) for k,v in A.items()});print('Pom. poludnie',nm({i for i in pom&pr if LL(i)[1]<53.75}))
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
open(P+'prices.js','w').write('// Ceny z cenników przewoźników, bilet normalny, klasa 2. Stan: 29.12.2026.\nself.CENY='+js({'t':{k:sq(v) for k,v in T.items()},'n':names,'r':R,'a':A})+';\n')
import os;print(os.path.getsize(P+'prices.js'))
