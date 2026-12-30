import json,re,collections as C
P='/home/user/mapa-kolejowa/'
s=open(P+'data.js').read();D=json.loads(re.sub(r',\s*([}\]])',r'\1',s[s.index('{'):s.rindex('}')+1]));ST=D['stations'];N={}
for i,r in enumerate(ST): N.setdefault(r[0],i)
t=open(P+'trains.js').read();a=t.index('self.RJ=')+8;J=json.loads(t[a:t.index(';\nif')])
G=C.defaultdict(set)
for l,st,_,ids in D['segs']:
    if D['lines'][l][4] in('m','z') or st!='a': continue
    v=[i if i>=0 else -i-1 for i in ids]
    for x,y in zip(v,v[1:]): G[x].add(y);G[y].add(x)
def flood(a,stop):
    stop={N[x] for x in stop};see={N[a]};q=[N[a]]
    while q:
        v=q.pop()
        if v in stop: continue
        for w in G[v]:
            if w not in see: see.add(w);q.append(w)
    return see
def listed(f):
    t=open(f'../cen/{f}.txt').read();n=[x.strip() for x in re.findall(r'(?:^|\s)\d{1,3}\.?\s+([A-ZŁŚŻŹĆ][^\d\n]*?)(?=\s{2,}|\s*$|\n)',t,re.M)]
    al={'Żurawica':'Żurawica Osobowa','Padew':'Padew Narodowa','Ostrów koło':'Ostrów koło Radymna','Horyniec Zdrój':'Horyniec-Zdrój','Strzyżów n/Wisłokiem':'Strzyżów nad Wisłokiem','Zaborów-Błonia':'Zaborów Błonia'}
    return {N[al.get(x,x)] for x in n if al.get(x,x) in N}
def served(ags,names=None):
    o=set()
    for p in J['poc']:
        if J['ag'][p[0]][0] in ags and (not names or p[1] in names):
            for h in J['seq'][p[3]]: o|=set(J['hops'][h if h>=0 else -h-1][:2])
    return o
nm=lambda S:sorted(ST[i][0] for i in S if ST[i][0])
import math
KX=111.32*math.cos(math.radians(52));LL=lambda i:(ST[i][1]/KX+19.3,52-ST[i][2]/111.32)
def flood_box(a,stop,b):
    ok={i for i in range(len(ST)) if b[0]<=LL(i)[0]<=b[1] and b[2]<=LL(i)[1]<=b[3]};stop={N[x] for x in stop};see={N[a]};q=[N[a]]
    while q:
        v=q.pop()
        if v in stop: continue
        for w in G[v]:
            if w not in see and w in ok: see.add(w);q.append(w)
    return see
POM=flood_box('Gdańsk Główny','Bukowo Człuchowskie,Czarne,Gardeja,Prabuty,Silno,Słosinko,Smętowo,Stare Pole,Sycewice,Szlachta'.split(','),(16.7,19.6,53.45,54.9))
MAL=flood_box('Kraków Główny','Wałki,Jasło,Żywiec,Bielsko-Biała Główna,Czechowice-Dziedzice,Katowice,Sędziszów,Mysłowice,Bukowno'.split(','),(18.98,21.5,49.1,50.6))
KUJ=listed('k1');KUA=KUJ|{i for i in served({'AR'}) if i not in POM and LL(i)[0]<19.62 and LL(i)[1]>52.7}
PODK=listed('p3')
