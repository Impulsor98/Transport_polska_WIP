exec(open('holes.py').read().split("seen=set()")[0].replace("print(","(lambda *a,**k:0)("))
own=C.defaultdict(set)
for q in SG:
    for v in q[3]: own[v if v>=0 else -v-1].add((LN[q[0]][0] or LN[q[0]][1])+q[1])
for n in['Warszawa ZOO','Warszawa Główna','Chmielów Zagumnie','Chmielów','Tarnobrzeg Olszynka','Tarnobrzeg','Tarnobrzeg Sobów','Rząsawa','Częstochowa Aniołów','Gdańsk Kokoszki','Gdańsk Kiełpinek','Wrocław Grabiszyn','Wrocław Nowy Dwór','Wrocław Muchobór','Siechnice','Święta Katarzyna','Wrocław Brochów','Świdnica Przedmieście','Świdnica Miasto','Słotwiny','Żakowice Południowe','Łódź Andrzejów Szosa','Psary','Kozłów','Starzyny','Warszawa Gdańska','Legionowo','Chotomów','Czechowice-Dziedzice','Żurawica','Stalowa Wola Rozwadów','Sucha Beskidzka','Tychy Grota Roweckiego','Koluszki']:
    if n in nm: print(n,sorted(own[nm[n]]),[(ST[o][0],round(w,1)) for o,w in adj[nm[n]].items()])
    else: print(n,'BRAK')
def way(a,b):
    D=route(nm[a]);v=nm[b];o=[]
    while v!=nm[a]:
        o.append(ST[v][0]);v=min(adj[v],key=lambda u:abs(D[u]+adj[v][u]-D[v]))
    return o[::-1]
print(way('Warszawa Centralna','Kraków Główny'))
