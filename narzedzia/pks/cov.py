import pickle,zipfile,csv,io,math,numpy as np
from scipy.spatial import cKDTree
KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
R=pickle.load(open('../flix/roads.pkl','rb'));P=[]
for w in R:
    for a,b in zip(w,w[1:]):
        n=max(1,int(math.dist(a,b)/.05));P+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
print(len(R),len(P));k=cKDTree(P)
for f in 'g_pks_nova g_komunikacja_beskidzka lka_bus g_powiat_swiecki sroda jaslo'.split():
    z=zipfile.ZipFile(f'z/{f}.zip');s=np.array([xy(float(r['stop_lon']),float(r['stop_lat'])) for r in csv.DictReader(io.TextIOWrapper(z.open('stops.txt'),'utf-8-sig')) if float(r['stop_lat'])>40]);d=k.query(s)[0]
    print(f,len(s),'mediana km',round(float(np.median(d)),3),'>100 m',int((d>.1).sum()),'>1km',int((d>1).sum()),'ramka',s.min(0).round(),s.max(0).round())
