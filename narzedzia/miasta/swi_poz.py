# przystanki, którym przewoźnik wpisał położenie 50.11111, 15.11111: ten sam przystanek w drugą stronę, OpenStreetMap, środek wsi
import json,re,math,collections as C
P=json.load(open('swi/przystanki.json'));ok=lambda v:50.7<float(v['xx'])<51.05 and 16.2<float(v['yy'])<16.8
nz=lambda n:re.sub(r'[^a-ząćęłńóśźż0-9]','',re.sub(r'\bul\.?|/?skrzyżowanie|/?centrum|/?pętla','',n.lower()))
O=C.defaultdict(list);W={}
for l in open('../nie/bus.jsonl'):
    x,y,t=json.loads(l)
    if 16.3<x<16.75 and 50.72<y<51.02 and t.get('name'):
        if t.get('place'):W.setdefault(nz(t['name']),(y,x))
        else:O[nz(re.sub(r'^Świdnica ','',t['name']))].append((y,x,t['name']))
if __name__=='__main__':
    zn=C.defaultdict(list)
    for k,v in P.items():
        if ok(v):zn[nz(v['opis'])].append((float(v['xx']),float(v['yy'])))
    for k,v in P.items():
        if ok(v):continue
        n=nz(v['opis']);w=re.sub(r'(i|ii|iii|iv|\d)+$','',n);w=nz(re.split(r'[-,/]| I',v['opis'])[0])
        print(k,v['opis'],'| zn',zn.get(n,'')[:2],'| osm',[(round(a,4),round(b,4)) for a,b,_ in O.get(n,[])],'| wieś',W.get(w))
    print(sorted({t[2] for v in O.values() for t in v}))
