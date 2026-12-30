import pickle,math,json,urllib.request,urllib.parse,ssl,concurrent.futures as F
KX=111.32*math.cos(math.radians(52));N=pickle.load(open('none.pkl','rb'));B=[]
for a,c,p,q in N:
    d=math.dist(p,q)
    if d>300:continue
    m=min(20,2+d*.12);x0,x1=sorted((p[0],q[0]));y0,y1=sorted((p[1],q[1]));bb=(52-(y1+m)/111.32,(x0-m)/KX+19.3,52-(y0-m)/111.32,(x1+m)/KX+19.3)
    k='motorway|trunk|primary|motorway_link|trunk_link|primary_link' if d>70 else 'motorway|trunk|primary|secondary|tertiary|motorway_link|trunk_link|primary_link' if d<45 else 'motorway|trunk|primary|secondary|motorway_link|trunk_link|primary_link'
    B.append('way[highway~"^(%s)$"](%.4f,%.4f,%.4f,%.4f);'%(k,*bb))
    m=1.2
    for x,y in(p,q):B.append('way[highway~"^(trunk|primary|secondary|tertiary|residential|unclassified|service)$"](%.4f,%.4f,%.4f,%.4f);'%(52-(y+m)/111.32,(x-m)/KX+19.3,52-(y-m)/111.32,(x+m)/KX+19.3))
print(len(N),len(B))
def get(i):
    q='[out:json][timeout:90];('+''.join(B[i::2])+');out geom qt;'
    r=urllib.request.Request('https://overpass-api.de/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'map-script/1.0'})
    try:return json.load(urllib.request.urlopen(r,timeout=100))['elements']
    except Exception as e:print(i,e);return None
with F.ThreadPoolExecutor(2) as e:R=list(e.map(get,range(2)))
W={w['id']:[((g['lon']-19.3)*KX,-(g['lat']-52)*111.32) for g in w['geometry']] for l in R if l for w in l};print(len(W),sum(map(len,W.values())))
if all(R):pickle.dump(list(W.values()),open('roads.pkl','wb'))
