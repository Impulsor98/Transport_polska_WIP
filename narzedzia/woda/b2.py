import pickle,json,math,collections as C,re,time,os
from shapely import wkb,make_valid,transform,STRtree
from shapely.geometry import Polygon,MultiPolygon,LineString,box
from shapely.ops import unary_union,linemerge
import numpy as np
KX=111.32*math.cos(math.radians(52));t0=time.time();T=lambda g:transform(wkb.loads(g),lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]))
s=open('/home/user/mapa-kolejowa/data.js').read();J=json.loads(s[s.index('DATA={')+5:s.rindex('}')+1]);bd=J['border'];PL=make_valid(unary_union([Polygon(r).buffer(0) for r in bd if len(r)>3]))
KL=PL.buffer(1.2).simplify(.1);print('Polska',round(PL.area),[len(r) for r in bd][:5])
polys=lambda g:[p for p in getattr(g,'geoms',[g]) for p in (getattr(p,'geoms',[p])) if p.geom_type=='Polygon']
from shapely import prepare
W=box(-640,-890,370,-60);N=PL.simplify(1).buffer(25);prepare(N);S=[]

for *_,w in pickle.load(open('sea.pkl','rb')):
    g=T(w)
    if N.intersects(g): S+=polys(make_valid(g.simplify(.006)).buffer(.012,join_style='mitre'))
    else: S+=polys(make_valid(g.simplify(.4)).buffer(.45,join_style='mitre'))
print(len(S),round(time.time()-t0));sea=unary_union(S).intersection(W);sea=[p for p in polys(sea) if p.area>1];print('morze',len(sea),sum(len(p.exterior.coords)+sum(len(i.coords) for i in p.interiors) for p in sea),round(time.time()-t0));pickle.dump(sea,open('mid2.pkl','wb'))
