# rozkład -> stacje mapy
import zipfile,csv,io,collections as C,re,json,pickle,sys,math
src=open('net.py').read().split('rows=json')[0];exec(src)
z=zipfile.ZipFile('../gtfs/new/pt.zip');w=zipfile.ZipFile('../gtfs/new/wkd.zip')
R=lambda f,z=z:csv.DictReader(io.TextIOWrapper(z.open(f),'utf-8-sig'))
t=open('base.js').read();t=t[t.index('{'):t.rindex('}')+1]
t=re.sub(r',\s*([}\]])',r'\1',t);DATA=json.loads(t);ST=DATA['stations']
stops={};PAR={}
for pre,zz in(('',z),('W',w)):
    for r in R('stops.txt',zz):
        a,b=xy(float(r['stop_lon']),float(r['stop_lat']));PAR[pre+r['stop_id']]=pre+(r.get('parent_station') or r['stop_id']);stops[pre+r['stop_id']]=(r['stop_name'],a,-b,r.get('country',''))
by=C.defaultdict(list)
for i,s in enumerate(ST):
    if s[0]: by[nn(s[0])].append(i)
for k,v in list(stops.items()):
    if v[0]=='Warszawa Zachodnia (Peron 9)': stops[k]=('Warszawa Zachodnia peron 9',)+tuple(v[1:]);print('peron 9',k,PAR.get(k))
used=C.Counter()
for r in R('stop_times.txt'): used[PAR[r['stop_id']]]+=1
wk={r['stop_id'] for r in R('stop_times.txt',w)}
for r in wk: used[PAR['W'+r]]+=1
M={};bad=[];far=[]
for s,c in used.items():
    n,x,y,cc=stops[s];d=lambda i:math.hypot(ST[i][1]-x,ST[i][2]-y)
    nm=n if s[0]!='W' else n
    q=[i for i in by.get(nn(nm),[]) if d(i)<6]
    if not q and s[0]=='W': q=[i for i in by.get(nn(nm+' WKD'),[]) if d(i)<2]
    if q: i=min(q,key=d);M[s]=i;(d(i)>1.2) and far.append((n,round(d(i),1)));continue
    i=min((i for i in range(len(ST)) if ST[i][0]),key=d);bad.append((c,n,s,cc,ST[i][0],round(d(i),2),ST[i][3]))
pickle.dump((M,bad,stops),open('tt1.pkl','wb'))
print(len(used),len(M),'daleko',far)
b=sorted([q for q in bad if q[5]<25],reverse=True);print(len(bad),len(b))
for q in b: print(*q,sep='|')
