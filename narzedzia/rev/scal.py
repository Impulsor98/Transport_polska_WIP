# scalanie słupków różnych przewoźników: ważniejsza paczka daje nazwę i miejsce (miejska → miejscowa → regionalna)
KN={k:i for i,k in enumerate(['warszawa',*PK])};LOC=['lebork','ostroleka','chelm','chojnice','ostrow','kutno','swidnica','kolobrzeg','wejherowo','rzeszow','bielsko','opole','konin','zielona','slupsk','kaliszm','elk','lomza','pila','swinoujscie','tczew','oswiecim','tomaszow','ciechanow','skarzysko','sochaczew','otwock','lublin','bialystok','radom','kielce','gdynia','koszalin','legnica','tarnow','walbrzych','siedlce','zamosc','rybnik','krosno','pabianice','jaroslaw','zakopane','szczytno','mlawa','goleniow','bytow','augustow','bielskp','opoczno','bochnia','wolsztyn','swieciem','nowydwor','skawina','sandomierz','wloclawek','zywiec','stargard','piotrkow','nowysacz','przemysl']
TOWN={'lębork','ostrołęka','chełm','chojnice','ostrów','ostrów wielkopolski','kutno','świdnica','kołobrzeg','warszawa','łódź','bielsko','biała','kraków','wrocław','poznań','gdańsk','sopot','rzeszów','opole','konin','dz','dziedzice','słupsk','kalisz','ełk','łomża','piła','świnoujście','tczew','oświęcim','ciechanów','sochaczew','otwock','gdynia','szczecin','lublin','bydgoszcz','białystok','katowice','toruń','radom','kielce','częstochowa','olsztyn','sosnowiec','bytom','zabrze','chorzów','tychy','dąbrowa','górnicza','ruda','śląska','będzin','elbląg','gorzów','koszalin','legnica','tarnów','wałbrzych','siedlce','zamość','rybnik','jastrzębie','zdrój','żory','krosno','pabianice','jarosław','zakopane','szczytno','mława','goleniów','bytów','augustów','bochnia','wolsztyn','świecie','skawina','ząbki','sulejówek','halinów','łomianki','grodzisk','mińsk','mazowiecki','maz','sandomierz','włocławek','żywiec','stargard','piotrków','trybunalski','nowy','sącz','przemyśl','grudziądz'}
wrd=lambda n:frozenset(re.findall(r'\w+',n.lower().replace('ul.','').replace('/',' ')))
def pasuje(a,b,d):
    x,y=a-TOWN or a,b-TOWN or b
    if d<.03: return 3
    if x==y and d<.2: return 0
    if (x<=y or y<=x) and d<.1: return 1
    if any(len(w)>2 for w in x&y) and d<.06: return 2
kol=sorted(PKS,key=lambda k:(0 if PKS[k]['city'] else 1 if k in LOC else 2,KN[k]));gr=C.defaultdict(list);zaj=C.defaultdict(set);LISTA=[]
def dodaj(p,ref,n): gr[int(p[0]//.2),int(p[1]//.2)].append((p,wrd(n),ref,n))
for i,t in enumerate(TR['st']): dodaj(t[1:3],('tram',i),t[0])
for k in kol:
    q=PKS[k];G=q['x']['G'];q['same']={};q['cud']={};q['tram']={};new=[];kand=[]
    ags_=C.defaultdict(set)
    for (ln,t,_2) in q['runs']:
        for g in t: ags_[g].add(ln[0])
    fd=lambda g:ags_[g]
    for g,b in q['B'].items(): zaj['tram',b-N0].add((k,'*'))
    for g in q['own']:
        p=G[g][1];w=wrd(G[g][0])
        for i in(-1,0,1):
            for j in(-1,0,1):
                for p2,w2,ref,n2 in gr.get((int(p[0]//.2)+i,int(p[1]//.2)+j),()):
                    if ref[0]=='tram' and q['city']: continue
                    d=D(p,p2)
                    if d<.2 and (m:=pasuje(w,w2,d)) is not None: kand.append((m,round(d,4),g,ref,n2))
    done=set()
    for m,d,g,ref,n2 in sorted(kand,key=lambda t:(t[0]==3 and t[1]>.015,t[0],t[1],t[2],str(t[3]))):
        if g in done or any(z[0]==k for z in zaj[ref]): continue
        done.add(g);zaj[ref].add((k,'*'));LISTA.append((k,G[g][0],ref[0],n2,round(d*1000)))
        if ref[0]=='tram': q['tram'][g]=ref[1];q['B'][g]=N0+ref[1]
        else: q['cud'][g]=ref
    q['own']=[g for g in q['own'] if g not in q['tram']]
    # dwóch przewoźników w jednej paczce: słupki z różnych źródeł, nigdy na tym samym kursie
    wolne=[g for g in q['own'] if g not in q['cud']];razem=C.defaultdict(set)
    if len({f for g in wolne for f in fd(g)})>1:
        for (_,t,_2) in q['runs']:
            s=set(t)
            for g in s: razem[g]|=s
        loc_=C.defaultdict(list)
        for g in wolne: loc_[int(G[g][1][0]//.2),int(G[g][1][1]//.2)].append(g)
        for g in wolne:
            if g in q['same']: continue
            p=G[g][1]
            for i in(-1,0,1):
                for j in(-1,0,1):
                    for h in loc_.get((int(p[0]//.2)+i,int(p[1]//.2)+j),()):
                        if h==g or h in q['same'] or g in q['same'] or h in q['same'].values() or fd(g)&fd(h) or h in razem[g]: continue
                        d=D(p,G[h][1])
                        if d<.2 and pasuje(wrd(G[g][0]),wrd(G[h][0]),d) is not None: q['same'][h]=g;razem[g]|=razem[h];LISTA.append((k,G[h][0],k,G[g][0],round(d*1000)))
    q['own']=[g for g in q['own'] if g not in q['same']]
    for g in q['own']:
        if g not in q['cud']: dodaj(G[g][1],(k,g),G[g][0])
open('scalone.txt','w').write('\n'.join(map(str,LISTA)))
