import json,pickle,heapq,collections,math
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
from dev import pts
d=json.load(open('dd.json'));S=d['st'];R=[r for r in pickle.load(open('pl.pkl','rb')) if r[0] in('standard_gauge',) and len(r[2])>1]
G=[LineString(r[2]) for r in R];T=STRtree(G);u=json.load(open('used.json'))
def path(p0,p1,box,lim):
    A=collections.defaultdict(list)
    for i in T.query(LineString(box).buffer(1.5)):
        c=R[i][2]
        for a,b in zip(c,c[1:]):
            w=math.dist(a,b)*(1.0);A[a].append((b,w));A[b].append((a,w))
    if not A:return None
    def nb(q):return sorted((math.dist(q,a),a) for a in A if math.dist(q,a)<.4)[:60]
    s,e=nb(p0),dict((a,w) for w,a in nb(p1))
    if not s or not e:return None
    D={};h=[(w*3,a,None) for w,a in s];heapq.heapify(h);prev={};best=(1e9,None)
    while h:
        w,a,pr=heapq.heappop(h)
        if a in D or w>lim or w>=best[0]:continue
        D[a]=w;prev[a]=pr
        if a in e and w+e[a]*3<best[0]:best=(w+e[a]*3,a)
        for b,l in A[a]:
            if b not in D:
                # bez zawracania na rozjazdach
                if pr:
                    v=(a[0]-pr[0],a[1]-pr[1]);z=(b[0]-a[0],b[1]-a[1]);
                    if v[0]*z[0]+v[1]*z[1]<0:continue
                heapq.heappush(h,(w+l,b,a))
    if best[1] is None:return None
    o=[];a=best[1]
    while a:o.append(a);a=prev[a]
    return o[::-1]
if __name__=='__main__':
  fix={}
  for o in json.load(open('devpl.json')):
      if o[8] not in u or o[1]<45:continue
      a,b,p=pts(o[8],d['tr'][o[8]]);L=LineString(p);q=path(p[0],p[-1],p,L.length*1.6+1)
      if not q or len(q)<2:print('BRAK',o[4],o[6],o[:3]);continue
      Q=LineString(q);h=max(Point(t).distance(Q) for t in p);same=o[0]
      print('OK  ' if h>.06 else 'mało',o[4],'-',o[6],'odch.',round(h*1000),'m, dł.',round(L.length,2),'→',round(Q.length,2),'końce',round(math.dist(p[0],q[0])*1000),round(math.dist(p[-1],q[-1])*1000),'| plan',o[2],o[3])
      if h>.06:fix[o[8]]=q
  json.dump(fix,open('fix.json','w'));print(len(fix))
