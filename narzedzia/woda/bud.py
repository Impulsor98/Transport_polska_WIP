import pickle,json,math,collections as C,re,time,os
from shapely import wkb,make_valid,transform,STRtree
from shapely.geometry import Polygon,MultiPolygon,LineString,box
from shapely.ops import unary_union,linemerge
import numpy as np
KX=111.32*math.cos(math.radians(52));t0=time.time();T=lambda g:transform(wkb.loads(g),lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]))
s=open('/home/user/mapa-kolejowa/data.js').read();J=json.loads(s[s.index('DATA={')+5:s.rindex('}')+1]);bd=J['border'];PL=make_valid(unary_union([Polygon(r).buffer(0) for r in bd if len(r)>3]))
KL=PL.buffer(1.2);print('Polska',round(PL.area),[len(r) for r in bd][:5])
polys=lambda g:[p for p in getattr(g,'geoms',[g]) for p in (getattr(p,'geoms',[p])) if p.geom_type=='Polygon']
lines=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='LineString']
P=[];L=C.defaultdict(list)
from shapely import prepare;prepare(KL)
for sub,cl,n,w in pickle.load(open('pl.pkl','rb')):
    if cl in('ditch','drain','fairway','wastewater','basin','moat','tidal_channel','dock'): continue
    g=T(w)
    if not KL.intersects(g): continue
    if g.geom_type=='LineString':
        if cl=='river' and n or cl=='canal' and n: L[n].append((g,cl))
    else:
        if cl!='lagoon' and not KL.contains(g): g=make_valid(g).intersection(KL)
        P+=[(p,cl) for p in polys(make_valid(g)) if p.area>.01 or cl in('river','canal') and p.area>.004]
print('wielokąty',len(P),'nazwy',len(L),round(time.time()-t0))
R=[]
for n,l in L.items():
    can=all(c=='canal' for _,c in l);gs=[g for g,_ in l];t=STRtree(gs);seen=set()
    for i in range(len(gs)):
        if i in seen: continue
        q=[i];seen.add(i);comp=[]
        while q:
            a=q.pop();comp.append(gs[a])
            for b in t.query(gs[a].buffer(1.5)):
                if b not in seen: seen.add(b);q.append(b)
        m=linemerge(unary_union(comp)) if len(comp)>1 else comp[0];m=m.intersection(KL);ln=m.length
        if ln<(12 if can else 6): continue
        R.append((n,4 if can else 1 if ln>=280 else 2 if ln>=110 else 3 if ln>=40 else 4,ln,lines(linemerge(m) if m.geom_type=='MultiLineString' else m)))
print('rzeki',len(R),C.Counter(r[1] for r in R),sorted([(r[0],round(r[2])) for r in R if r[1]==1],key=lambda t:-t[1]),round(time.time()-t0))
S=[]
W=box(-640,-890,370,-60);near=PL.buffer(45)
for *_,w in pickle.load(open('sea.pkl','rb')): S+=polys(make_valid(T(w)).intersection(W))
sea=unary_union([p.buffer(.002) for p in S]);print('morze',len(S),len(polys(sea)),round(sea.area),round(time.time()-t0))
pickle.dump((P,R,polys(sea),PL),open('mid.pkl','wb'))
