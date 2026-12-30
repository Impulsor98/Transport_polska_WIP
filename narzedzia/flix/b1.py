import pickle,json,re,math,collections as C
from datetime import date,timedelta
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union,nearest_points
S,T,L,cal=pickle.load(open('d.pkl','rb'));import zipfile,csv,io
z=zipfile.ZipFile('eu.zip');KX=111.32*math.cos(math.radians(52));xy=lambda lon,lat:((lon-19.3)*KX,-(lat-52)*111.32)
s=open('/home/user/mapa-kolejowa/data.js').read();D=json.loads(re.sub(r',\s*([}\]])',r'\1',s[s.index('{'):s.rindex('}')+1]))
PL=unary_union([Polygon([p[:2] for p in b]).buffer(0) for b in D['border']])
P={i:xy(float(q['stop_lon']),float(q['stop_lat'])) for i,q in S.items()};pl={i for i,q in S.items() if q['stop_timezone']=='Europe/Warsaw' and PL.distance(Point(P[i]))<3}
F0=date(2026,12,29);days=C.defaultdict(set)
ex=C.defaultdict(set)
for r in csv.DictReader(io.TextIOWrapper(z.open('calendar_dates.txt'),'utf-8-sig')):ex[r['service_id']].add(r['date'])
dd=lambda s:date(int(s[:4]),int(s[4:6]),int(s[6:]));W='monday tuesday wednesday thursday friday saturday sunday'.split()
# data usługi w UTC → polski dzień i minuta (zima: +60)
def bits(sv):
    c=cal[sv];a=dd(c['start_date']);b=dd(c['end_date']);o=set();x=max(a,F0-timedelta(3))
    while x<=min(b,F0+timedelta(33)):
        if c[W[x.weekday()]]=='1' and x.strftime('%Y%m%d') not in ex[sv]:o.add((x-F0).days)
        x+=timedelta(1)
    return o
m=lambda t:int(t[:-6])*60+int(t[-5:-3]);bad=re.compile('Waypoint|Ferr|Pre UK',re.I)
bd={i:PL.distance(Point(P[i])) for i in P};runs=[]
for t,l in L.items():
    if not any(x[1] in pl for x in l):continue
    b=bits(T[t]['service_id'])
    if not b:continue
    l=[x for x in l if not bad.search(S[x[1]]['stop_name'])];ix=[n for n,x in enumerate(l) if x[1] in pl];a,e=ix[0],ix[-1]
    keep=[n for n in range(a,e+1) if l[n][1] in pl]
    pre=[n for n in ([0,a-1] if a else [])];post=[n for n in ([e+1,len(l)-1] if e<len(l)-1 else [])]
    pre=sorted({n for n in pre if n==0 or bd[l[n][1]]<=75});post=sorted({n for n in post if n==len(l)-1 or bd[l[n][1]]<=75})
    k=pre+keep+post
    if len(k)<2:continue
    runs.append((T[t]['route_id'],[l[n][1] for n in k],[m(l[n][2])+60 for n in k],[m(l[n][3])+60 for n in k],b,t))
pickle.dump((runs,pl,P,bd),open('r.pkl','wb'))
print(len(runs),'kursów w okresie',len({r[0] for r in runs}),'linii')
u=C.Counter(i for r in runs for i in r[1]);print('PL używane',sum(i in pl for i in u))
print(' ; '.join(f"{S[i]['stop_name']}|{bd[i]:.0f}|{n}" for i,n in sorted(u.items(),key=lambda x:S[x[0]]['stop_name']) if i not in pl))
print('środkowe zagraniczne pominięte w tranzycie:',sum(1 for r in runs if any(i not in pl for i in r[1][1:-1])))
