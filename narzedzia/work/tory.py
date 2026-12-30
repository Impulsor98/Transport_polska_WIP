# poprawia przebieg torów w data.js na istniejące tory (Overture/OSM, standard_gauge); czyta kopię z bak6
import json,re,math
from shapely.geometry import LineString,Point
from shapely.ops import substring
import fix as F
from dev import pts
P='/home/user/mapa-kolejowa/';s=open('bak6/data.js').read();S=F.S;TR=F.d['tr'];m=1000
def way(p0,p1,cur,lim=None):
    q=F.path(p0,p1,cur,lim or LineString(cur).length*2+1);assert q,(p0,p1);Q=LineString(q);a,b=Q.project(Point(p0)),Q.project(Point(p1));return substring(Q,a,b)
def enc(a,b,L,pa=None,pb=None):
    c=list(L.simplify(.003).coords);pa=pa or S[a][1:3];pb=pb or S[b][1:3]
    c=[q for q in c if math.dist(q,pa)>.012 and math.dist(q,pb)>.012]
    x,y=round(pa[0]*m),round(pa[1]*m);o=[]
    for q in c:
        X,Y=round(q[0]*m),round(q[1]*m)
        if (X,Y)!=(x,y):o+=[X-x,Y-y];x,y=X,Y
    return o
new={}
for k in('43,1093','63,421','1518,1592','1909,1910','35,3857','35,3585','23,3586'):
    a,b,p=pts(k,TR[k]);w=way(p[0],p[-1],p);new[k]=enc(a,b,w);print(S[a][0],'-',S[b][0],round(LineString(p).length,2),'→',round(w.length,2),'pocz./kon. m',round(math.dist(w.coords[0],p[0])*m),round(math.dist(w.coords[-1],p[-1])*m))
# Rakowiec – Żwirki i Wigury – Służewiec – Okęcie i odgałęzienie na lotnisko
g=lambda i:tuple(S[i][1:3]);cur=[g(212),g(213),(115.6,-21),g(214),g(104)];M=way(g(212),g(104),cur,8);at=lambda i:M.interpolate(M.project(Point(g(i))))
dot={i:(round(at(i).x,3),round(at(i).y,3)) for i in(213,214)};print('kropki',{S[i][0]:(g(i),v) for i,v in dot.items()})
pos=lambda i:dot.get(i,g(i));sub=lambda a,b:substring(M,M.project(Point(pos(a))),M.project(Point(pos(b))))
for a,b in((212,213),(213,214)):new[f'{a},{b}']=enc(a,b,sub(a,b),pos(a),pos(b))
new['104,214']=enc(104,214,sub(104,214),pos(104),pos(214))
L=way(pos(214),g(223),[pos(214),(115.6,-18.8),g(223)],6);print('lotnisko',round(L.length,2),L.coords[0],L.coords[-1]);new['214,223']=enc(214,223,L,pos(214),g(223))
def one(t,a,b):
    assert t.count(a)==1,(t.count(a),a);return t.replace(a,b)
for k,v in new.items():
    if k=='214,223':s=one(s,'"104,223":'+json.dumps(TR['104,223'],separators=(',',':')),f'"214,223":'+json.dumps(v,separators=(',',':')))
    else:s=one(s,f'"{k}":'+json.dumps(TR[k],separators=(',',':')),f'"{k}":'+json.dumps(v,separators=(',',':')))
for i,v in dot.items():s=one(s,f'["{S[i][0]}",{S[i][1]},{S[i][2]}',f'["{S[i][0]}",{v[0]},{v[1]}')
s=one(s,'[239,"a",0,[104,223]]','[239,"a",0,[214,223]]');open(P+'data.js','w').write(s)
t=open('bak6/trains.js').read();t=one(t,'[223,104,214]','[223,214]');open(P+'trains.js','w').write(t);json.dump({k:v for k,v in new.items()},open('new.json','w'))
