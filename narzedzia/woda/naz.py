import pickle,json,math,collections as C,re
from shapely.geometry import Point,LineString
from shapely.ops import polylabel,linemerge,unary_union
from shapely import STRtree
import numpy as np
from shapely import wkb,make_valid,transform,prepare
KX=111.32*math.cos(math.radians(52));T=lambda g:transform(wkb.loads(g),lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]))
P,R,PL=pickle.load(open('mid1.pkl','rb'));KL=PL.buffer(.2);prepare(KL);J=[]
bad=re.compile(r'^(staw|stawy|jezioro|zbiornik|zalew|basen|gliniank[ai]|zbiornik (retencyjny|przeciwpożarowy|wodny)|staw (nr|hodowlany).*|\d.*|osadnik.*)$',re.I)
XY=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
for sub,cl,n,w in pickle.load(open('pl.pkl','rb')):
    if not n or cl in('river','canal','stream','ditch','drain','fairway','wastewater','basin','moat','dock') or bad.match(n.strip()): continue
    g=T(w)
    if g.geom_type not in('Polygon','MultiPolygon'): continue
    if not g.is_valid: g=make_valid(g)
    q=max((p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon'),key=lambda p:p.area,default=None)
    if q is None or q.area<.04 or not KL.contains(q.representative_point()): continue
    J.append((q.area,n.split('/')[0].split(';')[0].strip(),q))
J.sort(key=lambda t:-t[0]);o=[];seen=C.defaultdict(list)
for a,n,q in J:
    s=q.simplify(max(.005,math.sqrt(a)*.02));p=polylabel(s,max(.01,math.sqrt(a)*.05));r=q.exterior.distance(p)
    if any(math.dist(z,(p.x,p.y))<max(1.5,3*math.sqrt(a)) for z in seen[n]): continue
    seen[n].append((p.x,p.y));n=re.sub(r'^(Jezioro|jezioro) ','Jez. ',n)
    o.append([n,round(p.x,2),round(p.y,2),round(max(2.2,24/math.sqrt(a)),1)])
print('jeziora',len(o),o[:12]);M=[]
for n,lon,lat,k0,k1 in[('Morze Bałtyckie',17.3,55.25,0,14),('Zatoka Gdańska',19.0,54.53,2.5,60),('Zatoka Pomorska',14.55,54.15,2.5,60),('Zalew Szczeciński',14.33,53.78,5,200),('Zalew Wiślany',19.62,54.38,5,200),('Zatoka Pucka',18.6,54.62,9,200)]:
    x,y=XY(lon,lat);o=[q for q in o if q[0]!=n];M.append([n,round(x,1),round(y,1),k0,k1])
LV=[2,4.5,10,22,50,110];RZ=[];G=C.defaultdict(list)
for n,r,ln,l in R: G[n].append((r,ln,l))
for li,kk in enumerate(LV):
    sp=520/kk;c=0
    for n,q in G.items():
        for r,ln,l in q:
            if [1,1.6,5,26][r-1]>kk or ln*kk<260: continue
            put=[]
            for g in sorted(l,key=lambda g:-g.length):
                need=(len(n)*7+30)/kk
                if g.length<need*1.3: continue
                m=max(1,round(g.length/sp))
                for i in range(m):
                    mid=(i+.5)*g.length/m;best=None
                    for d in np.linspace(-.32,.32,17):
                        t=mid+d*g.length/m
                        if t<need/2 or t>g.length-need/2: continue
                        a,b,e=g.interpolate(t-need/2),g.interpolate(t+need/2),g.interpolate(t)
                        dev=max(LineString([a,b]).distance(g.interpolate(t+z*need)) for z in(-.35,-.2,0,.2,.35));z=(dev/need+abs(d)*.12,e,a,b)
                        if best is None or z[0]<best[0]: best=z
                    if not best or best[0]>.2: continue
                    e=best[1]
                    if any(math.dist(v,(e.x,e.y))<sp*.55 for v in put) or not KL.contains(e): continue
                    an=math.degrees(math.atan2(best[3].y-best[2].y,best[3].x-best[2].x));an=an-180 if an>90 else an+180 if an<-90 else an
                    put.append((e.x,e.y));RZ.append((n,li,e.x,e.y,an));c+=1
    print('poziom',kk,c)
nn=sorted({t[0] for t in RZ});ix={n:i for i,n in enumerate(nn)};by=[[] for _ in LV]
for n,li,x,y,a in RZ: by[li]+=[ix[n],round(x*20),round(y*20),round(a)]
s='onNazwy('+json.dumps(dict(j=M+[q+[0] for q in o],n=nn,lv=LV,r=by),ensure_ascii=False,separators=(',',':'))+');\n'
open('/home/user/mapa-kolejowa/woda/nazwy.js','w').write(s);print(len(s)//1024,'kB')
