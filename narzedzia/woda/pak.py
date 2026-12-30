import pickle,json,os,collections as C,glob
from shapely.geometry import box,Polygon
from shapely import STRtree
P,R,PL=pickle.load(open('mid1.pkl','rb'));sea=pickle.load(open('mid2.pkl','rb'));O='/home/user/mapa-kolejowa/woda/';os.makedirs(O,exist_ok=True)
for f in glob.glob(O+'*.js'): os.remove(f)
J=lambda x:json.dumps(x,separators=(',',':'))
polys=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon'] if not g.is_empty else []
lines=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='LineString'] if not g.is_empty else []
def enc(c,q,ring):
    o=[];a=b=0;l=None
    for x,y in c:
        x,y=round(x*q),round(y*q)
        if l is None or (x,y)!=l: o+=[x-a,y-b];a,b=x,y;l=(x,y)
    if ring and len(o)>4 and sum(o[0::2])==o[0] and sum(o[1::2])==o[1]: o=o[:-2]
    return o
from shapely.geometry.polygon import orient
def rings(p,q,mn):
    p=orient(p)
    r=[enc(p.exterior.coords,q,1)]+[enc(i.coords,q,1) for i in p.interiors if Polygon(i).area>mn];return [t for t in r if len(t)>=6]
near=PL.simplify(1).buffer(30)
# zgrubnie: cały kraj
A=[];
for p in sea:
    n=p.intersection(near).simplify(.12);f=p.difference(PL.simplify(1).buffer(29)).simplify(1)
    for g in polys(n)+polys(f): A+=rings(g,20,1.5)
for p,cl in P:
    if cl in('river','canal'):
        if p.area>1.5: A+=rings(p.simplify(.1),20,.5)
    elif p.area>.8: A+=rings(p.simplify(.08 if p.area<20 else .12),20,.3)
Ln=[[],[],[]]
for n,r,ln,l in R:
    if r<4:
        for g in l:
            if g.length>.6: Ln[r-1].append(enc(g.simplify(.12).coords,20,0))
s='onWoda(-1,'+J([20,A,Ln])+');\n';open(O+'kraj.js','w').write(s);print('kraj',len(s)//1024,'kB, wielokąty',len(A),'linie',[len(x) for x in Ln],'punkty',sum(len(a) for a in A)//2,sum(len(a) for x in Ln for a in x)//2)
# dokładnie: kwadraty 60 km
Q=60;x0,y0,x1,y1=PL.buffer(8).bounds;tl=[];tot=0;NP=PL.simplify(.5).buffer(6)
pp=[p for p,_ in P];tp=STRtree(pp);rl=[(g,r) for _,r,_,l in R for g in l];tr=STRtree([g for g,_ in rl])
from shapely import prepare
for i in range(int(x0//Q),int(x1//Q)+1):
    for j in range(int(y0//Q),int(y1//Q)+1):
        b=box(i*Q-.03,j*Q-.03,(i+1)*Q+.03,(j+1)*Q+.03)
        if not NP.intersects(b): continue
        A=[];Ln=[[],[],[],[]]
        for s in sea:
            for g in polys(s.intersection(b)): A+=rings(g.simplify(.008),200,.002)
        for n in tp.query(b,predicate='intersects'):
            for g in polys(pp[n].intersection(b)): A+=rings(g.simplify(.008 if g.area>.3 else .005),200,.002)
        for n in tr.query(b,predicate='intersects'):
            for g in lines(rl[n][0].intersection(b)): Ln[rl[n][1]-1].append(enc(g.simplify(.01).coords,200,0))
        if not A and not any(Ln): continue
        k=len(tl);s=f'onWoda({k},'+J([200,A,Ln])+');\n';open(O+f'{k}.js','w').write(s);tl.append([i*Q,j*Q]);tot+=len(s)
print('kwadraty',len(tl),tot//1024,'kB, największy',max(os.path.getsize(O+f'{k}.js') for k in range(len(tl)))//1024)
open('tl.json','w').write(J(tl))
