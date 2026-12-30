import pickle,math,json,numpy as np
from shapely import wkb,transform,box
from shapely.geometry import Polygon,Point,MultiPolygon
from shapely.ops import polylabel
KX=111.32*math.cos(math.radians(52));T=lambda g:transform(wkb.loads(g),lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]))
P=[['Lotnisko Chopina','WAW',114.75,-18.9],['Warszawa-Modlin','WMI',92.57,-49.6],['Kraków-Balice','KRK',34.28,214.7],['Katowice-Pyrzowice','KTW',-15.5,170.3],['Gdańsk','GDN',-57.06,-265.26],['Wrocław','WRO',-165.7,99.1],['Poznań-Ławica','POZ',-169.45,-46.1],['Rzeszów-Jasionka','RZE',186.7,209.78],['Szczecin-Goleniów','SZZ',-301.8,-177.4],['Lublin','LUZ',233.95,85.15],['Bydgoszcz','BZG',-89.22,-121.77],['Łódź','LCJ',7.0,30.31],['Olsztyn-Mazury','SZY',112.9,-165.7],['Warszawa-Radom','RDO',130.39,67.5],['Zielona Góra-Babimost','IEG',-239.95,-15.4]]
o=pickle.load(open('lot.pkl','rb'));AP={t['iata']:T(g) for c,n,g,t in o if t.get('iata')}
G=[(c,T(g)) for c,n,g,t in o if c in('runway','taxiway','apron')]
out=[]
for n,i,x,y in P:
    a=AP[i];r=a.representative_point();b=a.buffer(.05);R=[];X=[];A=[]
    for c,g in G:
        if not b.intersects(g):continue
        for q in getattr(g,'geoms',[g]):
            q=q.simplify(.005);l=list((q.exterior if q.geom_type=='Polygon' else q).coords) if q.geom_type in('Polygon','LineString') else []
            if len(l)<2:continue
            e=[];px=py=0
            for u,v in l:
                u,v=round(u*200),round(v*200);e+=[u-px,v-py];px,py=u,v
            (A if q.geom_type=='Polygon' else R if c=='runway' else X).append(e)
    if any(1 for q in R): 
        # środek najdłuższego pasa
        def L(e):return max(math.hypot(e[2*j],e[2*j+1]) for j in range(1,len(e)//2))
    out.append([n,i,round(r.x,2),round(r.y,2),x,y,A,R,X]);print(n,len(A),len(R),len(X),round(a.area,2))
s=open('/home/user/mapa-kolejowa/woj.js').read();J=json.loads(s[s.index('self.WOJ=')+9:].rstrip().rstrip(';'));W=[]
for n,rs in J:
    ps=[]
    for d in rs:
        x=y=0;p=[]
        for i in range(0,len(d),2):x+=d[i];y+=d[i+1];p.append((x/100,y/100))
        if len(p)>3:ps.append(Polygon(p).buffer(0))
    g=max(ps,key=lambda q:q.area);c=polylabel(max(getattr(g,'geoms',[g]),key=lambda q:q.area),1);D=g.boundary;b=g.bounds;C=[]
    for u in np.arange(b[0],b[2],9):
        for v in np.arange(b[1],b[3],9):
            z=Point(u,v)
            if g.contains(z) and D.distance(z)>14 and z.distance(c)<75:C.append((z.distance(c),round(u,1),round(v,1)))
    C.sort();pick=[(round(c.x,1),round(c.y,1))]
    for _,u,v in C:
        if len(pick)<14 and all(math.hypot(u-e,v-f)>13 for e,f in pick):pick.append((u,v))
    W.append([n,[w for z in pick for w in z]]);print(n,len(pick),end='; ')
f='/home/user/mapa-kolejowa/szczegoly.js'
open(f,'w').write('// Lotniska: OpenStreetMap przez Overture Maps, ODbL. [nazwa, kod, x, y, terminal x, y, płyty, pasy, drogi kołowania]; nazwy województw z miejscami na podpis.\nself.LOTN='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\nself.WOJN='+json.dumps(W,ensure_ascii=False,separators=(',',':'))+';\n')
import os;print(os.path.getsize(f))
