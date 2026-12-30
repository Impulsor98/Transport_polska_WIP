# wspólne miejsca FlixBusa i innych autobusów: HUB[nr] = (1 dworzec / 0 przystanek, słupki)
FX0=js('przed/flix.js');HUB={};NAZ={};DWN={};DWC=set()
SPEC={'Warszawa, Dworzec Zachodni':'Warszawa, dworzec autobusowy Zachodnia','Kraków, dworzec MDA':'Kraków, dworzec autobusowy MDA','Katowice, dworzec Sądowa':'Katowice, dworzec autobusowy Sądowa','Lublin, Dworzec Lublin':'Lublin, dworzec autobusowy','Łomża, dworzec miejski':'Łomża, dworzec autobusowy','Słupsk, ul. Towarowa, dworzec autobusowy':'Słupsk, dworzec autobusowy','Ełk, ul. Dąbrowskiego, dworzec':'Ełk, dworzec autobusowy','Nowy Sącz, dworzec MDA':'Nowy Sącz, dworzec autobusowy MDA','Sierpc, dworzec PKS':'Sierpc, dworzec autobusowy','Hrubieszów, dworzec':'Hrubieszów, dworzec autobusowy','Kraków, dworzec Czyżyny':'Kraków, dworzec autobusowy Czyżyny'}
DW=re.compile(r'd\.\s?a\.|dworzec|dw\.|\bmda\b|\bpks\b|centrum przesiadkowe|terminal',re.I);LOT=re.compile(r'lotnisk|airport|port lotniczy|terminal',re.I)
bez=lambda n:frozenset(w for w in wrd(n) if w not in{'ul','pl','plac','al','końcowy','d','a','im'})
slup=[(PKS[k]['x']['G'][g][1],PKS[k]['x']['G'][g][0],k,g) for k in PKS for g in PKS[k]['own'] if g not in PKS[k]['cud']]
siat=C.defaultdict(list)
for q in slup: siat[int(q[0][0]//.2),int(q[0][1]//.2)].append(q)
for i,t in enumerate(FX0['st']):
    n=t[0];nn=SPEC.get(n,n);NAZ[n]=nn;st=bool(re.search('dworzec autobusowy|centrum przesiadkowe',nn));mia=wrd(n.split(',')[0]);m=[]
    if t[3]&32: continue
    for a in(-1,0,1):
        for b in(-1,0,1):
            for p,name,k,g in siat.get((int(t[1]//.2)+a,int(t[2]//.2)+b),()):
                d=D(t[1:3],p);x,y=bez(n)-mia,bez(name)-mia
                if d<.03 or d<.06 or d<.12 and (st and DW.search(name) and not re.search('pkp',name,re.I) or LOT.search(n) and LOT.search(name) and not re.search('odloty',name,re.I) or x and y and (x<=y or y<=x)): m.append((d,k,g,name))
    if not m and not st: continue
    m.sort();HUB[i]=(int(st),[(k,g) for _,k,g,_ in m])
    for d,k,g,name in m:
        x,y=bez(n)-mia,bez(name)-mia
        if st and DW.search(name) and not PKS[k]['city'] and k not in LOC or x and y and(x<=y or y<=x): DWC.add((k,g))
        if st and DW.search(name) and not PKS[k]['city'] and k not in LOC: DWN[k,g]=nn;
    if m: print('  wspólne:',nn,[(k,name,round(d*1000)) for d,k,g,name in m])
print('dworców',sum(h[0] for h in HUB.values()),'wspólnych miejsc',sum(bool(h[1]) for h in HUB.values()))
