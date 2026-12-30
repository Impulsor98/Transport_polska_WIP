import pickle,json,math
from scipy.spatial import cKDTree
_,S=pickle.load(open('seg.pkl','rb'))
s=[s for s in S if s['src'].startswith('w222567054')][0];print([(round(a,3),round(b,3)) for a,b in s['g'][::20]])
N=json.load(open('net.json'));KX=111.32*math.cos(math.radians(52))
O=json.load(open('b.json'))['elements']
nm=['Mikołajki','Woźnice','Olszewo','Skorzewo','Gołubie Kaszubskie','Leszczydół','Górzyniec','Besko','Krzeszna','Pasieki','Szklarska Poręba Średnia']
for x in N['nodes']:
    if x['n'] in nm:
        p=x['p'];ll=(p[0]/KX+19.3,p[1]/111.32+52)
        print(x['n'],[round(q,4) for q in ll],x.get('h'),[(round(e.get('lon',0),4),round(e.get('lat',0),4)) for e in O if e.get('tags',{}).get('name')==x['n']][:4])
