import pickle,json,math,re,collections as C,openpyxl,numpy as np
from scipy.spatial import cKDTree
exec(open('net.py').read().split('rows=json')[0])
D=pickle.load(open('lay.pkl','rb'));used,nodes,segs,names,E=[D[k] for k in('used','nodes','segs','names','E')];X=[nodes[v]['p'] for v in used]
ix={v:i for i,v in enumerate(used)}
pop=json.load(open('pop.json'));T=cKDTree([xy(p[3],p[4]) for p in pop])
w=openpyxl.load_workbook('plk/N_ZAL_2.18_v30_publ.xlsx',read_only=True);per=C.Counter(nn(r[0]) for r in list(w.worksheets[1].iter_rows(values_only=True))[7:] if r[0])
ln=C.defaultdict(set);stt=C.defaultdict(set)
for s in segs:
    for v in s[3]: ln[v].add(s[0]);stt[v].add(s[1])
city={}
sc=[]
main={'Warszawa Centralna','Kraków Główny','Gdańsk Główny','Poznań Główny','Szczecin Główny','Wrocław Główny','Lublin Główny','Białystok','Łódź Fabryczna','Rzeszów Główny','Katowice','Olsztyn Główny','Bydgoszcz Główna','Toruń Główny','Kielce Główne','Opole Główne','Zielona Góra Główna','Gorzów Wielkopolski','Częstochowa','Gdynia Główna','Radom Główny','Koszalin','Słupsk','Przemyśl Główny','Suwałki','Zakopane','Jelenia Góra','Wałbrzych Główny','Legnica','Kutno','Tarnów','Nowy Sącz','Zamość','Siedlce','Piła Główna','Elbląg','Ełk','Kołobrzeg','Świnoujście','Hel','Terespol','Chełm','Ostrołęka','Kalisz','Leszno','Bielsko-Biała Główna','Gliwice','Płock','Iława Główna'}
top=['Warszawa Centralna','Kraków Główny','Wrocław Główny','Poznań Główny','Gdańsk Główny','Katowice','Łódź Fabryczna','Szczecin Główny','Lublin Główny','Białystok','Bydgoszcz Główna','Rzeszów Główny','Olsztyn Główny','Kielce Główne','Toruń Główny','Opole Główne','Zielona Góra Główna','Gorzów Wielkopolski','Częstochowa','Radom Główny','Gdynia Główna']
print('brak:',[m for m in main if nn(m) not in {nn(nodes[v]['n']) for v in used}])
for v in used:
    n=nodes[v]['n'];b=0;k=nn(n)
    for j in T.query_ball_point(nodes[v]['p'],9):
        q=nn(pop[j][0]);pp=pop[j][1] or 0
        if k==q or nn(re.sub(r'\b(Głów\w*|Miasto|Centraln\w*|Osobowa)\b','',n))==q: b=max(b,pp)
        elif k.startswith(q) and len(q)>3: b=max(b,pp*.04)
    x=math.log10(b+300)*2+.9*min(4,len(ln[v])-1)+.12*min(16,per[k])
    if re.search(r'Głów',n): x+=2
    if n in main: x+=8
    if n in top: x+=30-top.index(n)
    if not nodes[v]['a']: x-=4
    if re.search('ąskotor',n) or all(l[0]=='W' and l!='WKD' for l in ln[v]): x-=3
    if nodes[v].get('b'): x-=20
    if not n: x-=99
    sc.append(x)
order=sorted(range(len(used)),key=lambda i:-sc[i]);print([nodes[used[i]]['n'] for i in order[:90]])
rank={i:r for r,i in enumerate(order)};re_={used[i]:r for r,i in enumerate(order)}
def nice(s):
    if s!=s.upper() : return s
    s=' '.join(w.capitalize() if w not in('NAD','KOŁO') else w.lower() for w in s.lower().title().split());return s.replace('Podg ','podg. ')
# kolory: sąsiadujące linie różne
PAL=['#DC241F','#2456E6','#0B8A3C','#B0207A','#F386A1','#B26300','#EE7C0E','#0098D4','#7C8590','#00A29A','#EDB900','#8061C0','#84B817','#A08A3C']
km=C.Counter()
for s in segs: km[s[0]]+=sum(dist(nodes[a]['p'],nodes[b]['p']) for a,b in zip(s[3],s[3][1:]))
nb=C.defaultdict(set)
for v in used:
    for a in ln[v]: nb[a]|=ln[v]-{a}
col={'WKD':4,'448':12,'1':0,'2':1,'3':2,'9':3,'4':6,'131':7,'7':5,'8':9,'271':6,'353':11,'202':1,'273':12};use=C.Counter()
for l,_ in km.most_common():
    if l in col: use[col[l]]+=1;continue
    bad={col[m] for m in nb[l] if m in col};c2=C.Counter(col[k] for m in nb[l] for k in nb[m] if k in col)
    c=min((c for c in range(len(PAL)) if c not in bad),key=lambda c:(c2[c]*2+use[c]*.15),default=min(range(len(PAL)),key=lambda c:use[c]));col[l]=c;use[c]+=1
lines=list(km);li={l:i for i,l in enumerate(lines)};notes=['']
S=[]
for s in segs:
    if s[2] not in notes: notes.append(s[2])
    S.append([li[s[0]],s[1],notes.index(s[2]),[re_[v] if v>=0 else -re_[-v-1]-1 for v in s[4]]])
Nn=[]
for i in order:
    v=used[i];x=nodes[v];f=(1 if x['a'] else 0)|(2 if x.get('b') else 0)|(4 if x.get('h') else 0)|(8 if 'b' in stt[v] and not x['a'] else 0)|(16 if x.get('req') else 0)
    n=x['n'];n=nice(n) if n==n.upper() else n
    Nn.append([n.replace(' (Gr)','').replace('(Gr)',''),round(float(X[i][0]),3),round(float(-X[i][1]),3),f])
Ln=[[ '' if l[0] in 'NW' and l!='WKD' else l,nice(names[l]),PAL[col[l]],round(km[l]),'w' if l[0]=='W' and l!='WKD' or l[:2]=='WN' else ''] for l in lines]
pl=pickle.load(open('seg.pkl','rb'))[0]
from shapely.ops import transform
from shapely.geometry import MultiPolygon
g=transform(lambda x,y,z=None:((x-19.3)*KX,-(y-52)*111.32),pl).simplify(.12);gs=[p for p in (g.geoms if g.geom_type!='Polygon' else [g]) if p.area>6]
B=[[[round(a,2),round(b,2)] for a,b in p.exterior.coords] for p in gs];print('kontur',[len(b) for b in B])
tot=C.Counter()
for s in segs: tot[s[1]]+=sum(dist(nodes[a]['p'],nodes[b]['p']) for a,b in zip(s[3],s[3][1:]))
from shapely.geometry import LineString
EP={};np_=0
for (a,b),p in E.items():
    ra,rb=re_[a],re_[b];q=list(LineString(p).simplify(.025).coords) if len(p)>2 else p
    if ra>rb: ra,rb=rb,ra;q=q[::-1]
    f=[];px,py=[round(c*100) for c in q[0]]
    for x,y in q[1:-1]: x,y=round(x*100),round(y*100);f+=[x-px,py-y];px,py=x,y   # przyrosty po 10 m, oś y w dół
    if f: EP[f'{ra},{rb}']=f;np_+=len(f)//2
print('punkty torów',np_)
js=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
open('base.js','w').write('// Wygenerowane: punkty i statusy PKP PLK (stan 17.12.2026), polozenia OpenStreetMap / Overture Maps (ODbL)\nconst DATA={\n"stations":[\n'+',\n'.join(map(js,Nn))+'],\n"lines":[\n'+',\n'.join(map(js,Ln))+'],\n"notes":'+js(notes)+',\n"segs":[\n'+',\n'.join(map(js,S))+'],\n"border":'+js(B)+',\n"tracks":{\n'+',\n'.join(f'{js(k)}:{js(v)}' for k,v in EP.items())+'}};\n')
print(len(Nn),len(Ln),tot)
