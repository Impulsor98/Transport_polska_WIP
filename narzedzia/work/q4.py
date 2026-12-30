exec(open('holes.py').read().split("nm={s[0]")[0].replace("print(","(lambda *a,**k:0)("))
B=json.load(open('b.json'))['elements'];KX=111.32*math.cos(math.radians(52))
P=[(i,s) for i,s in enumerate(ST) if s[0]]
pr=[]
for x in range(len(P)):
    for y in range(x):
        a,b=P[x][1],P[y][1];dd=math.hypot(a[1]-b[1],a[2]-b[2])
        if dd<.35: pr.append((round(dd*1000),b[0],a[0],a[3],b[3]))
pr.sort();print(len(pr));print(pr)
def osm(n): return [(e['tags'].get('railway'),e['tags'].get('station'),round((e.get('lon') or 0),4),round((e.get('lat') or 0),4)) for e in B if e.get('tags',{}).get('name')==n]
for n in['Warszawa Centralna','Warszawa Śródmieście','Warszawa Śródmieście WKD','Warszawa Ochota','Warszawa Ochota WKD','Spała','Warszawa Ulrychów','Stalowa Wola Charzewice','Sucha Beskidzka Zamek','Tychy Lodowisko','Legionowo Przystanek','Żurawica Osobowa','Żurawica','Czechowice-Dziedzice Przystanek','Czechowice-Dziedzice']:
    print(n,osm(n),[(round(s[1]/KX+19.3,4),round(-s[2]/111.32+52,4)) for s in ST if s[0]==n])
R=json.load(open('pts.json'))
for l in['53','509','565','625','696','277','20','4','64']: print(l,[(r[2],r[3],r[4],r[5]) for r in R if r[0]==l])
nm={s[0]:i for i,s in reversed(list(enumerate(ST)))}
for q in SG:
    if LN[q[0]][0] in('277','20','64','4','285','274','541','53','565','625','696','509'): print(LN[q[0]][0],q[1],[ST[v if v>=0 else -v-1][0]+('' if v>=0 else '~') for v in q[3]])
