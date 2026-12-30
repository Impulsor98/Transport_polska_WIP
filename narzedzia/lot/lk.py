import pickle,math,numpy as np
from shapely import wkb,transform
KX=111.32*math.cos(math.radians(52));T=lambda g:transform(wkb.loads(g),lambda a:np.column_stack([(a[:,0]-19.3)*KX,-(a[:,1]-52)*111.32]))
o=pickle.load(open('lot.pkl','rb'))
for c,n,g,t in o:
    if c in('international_airport','regional_airport') or c=='airport' and t.get('iata'):
        G=T(g);p=G.representative_point();print(c,n,G.geom_type,round(p.x,2),round(p.y,2),t.get('iata'),t.get('icao'))
