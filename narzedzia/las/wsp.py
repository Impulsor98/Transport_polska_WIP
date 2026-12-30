import pickle,json,math,collections as C,os,sys,re,time
import numpy as np,shapely
from shapely import wkb,make_valid,transform,prepare,STRtree
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
KX=111.32*math.cos(math.radians(52));Q=60
T=lambda g:transform(wkb.loads(g),lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]))
PL=pickle.load(open('../woda/mid1.pkl','rb'))[2];KL=PL.buffer(.05).simplify(.02);prepare(KL)
polys=lambda g:[p for x in getattr(g,'geoms',[g]) for p in getattr(x,'geoms',[x]) if p.geom_type=='Polygon' and not p.is_empty]
