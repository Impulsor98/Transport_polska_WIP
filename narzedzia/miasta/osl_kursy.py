# Piotrków Tryb.: tablice przystankowe → pełne kursy (łączone po numerze kursu) → GTFS
import re,glob,json,html,collections as C
D='/sciezka/robocza/miasta/ostr/';H=D+'html/'
rd=lambda f:html.unescape(open(f,encoding='utf8',errors='replace').read())
ST={str(q[0]):(q[1],q[4],q[5],q[2]) for q in json.load(open(H+'mapa.json'))}
TYP={'Robocze':'W','Niedz. i Św.':'N','Powszedni':'W','Wakacje i ferie':'F','Soboty':'S','Niedziele i Święta':'N'}
K={};LIN={};DZ=C.Counter()
for f in sorted(glob.glob(H+'tt_*')):
    _,st,r,di=f.split('/')[-1].split('_');s=rd(f);LIN[r]=re.search(r'Wybrana linia: (\w+)',s)[1]
    for t in re.findall(r'<table class="tt-hidden-table">(.*?)</table>',s,re.S):
        d=re.search(r'typu dnia: ([^"]*)"',t)[1];DZ[d]+=1
        for x in re.split(r'<span class="departure ',t)[1:]:
            dr=re.search(r'(\d+_\d+)"',x)[1];k=int(re.search(r'/Trip/Index/(\d+)',x)[1]);h,m=map(int,re.search(r'aria-label="(\d+):(\d+)',x).groups())
            q=K.setdefault(k,dict(r=r,di=di,dr=dr,d=TYP[d],s=[],n=set()));assert (q['r'],q['dr'],q['d'])==(r,dr,TYP[d]),(f,k,q,dr,d)
            q['s'].append((h*60+m+1440*(h<3),st));q['n']|=set(re.findall(r'title="([^"]*)"',x))
TR={}
for f in glob.glob(H+'tr_*'):
    s=rd(f);m=f.split('/')[-1].split('_');c=f'{m[3]}_{m[4]}';P={}
    for x in re.findall(r'<text ([^>]*)>(.*?)</text>',s,re.S):
        if f'bs_{c}' not in x[0]:continue
        if 'bsi=' not in x[0]:continue
        n=int(re.search(r'bsi="(\d+)"',x[0])[1]);t=' '.join(re.sub(r'<[^>]*>|\s+',' ',x[1]).split());p=P.setdefault(n,['',0])
        if 'text-time' in x[0]:p[1]=int(re.search(r'\d+',t)[0])
        else:p[0]=t
    TR[c]=[P[n] for n in sorted(P)]
    if all(p[1] for p in TR[c][1:] if p!=min(TR[c],key=lambda p:p[1])):TR[c].sort(key=lambda p:p[1]) # na rysunku pętle są nie po kolei
# kierunki bez rysunku trasy: przebieg z podglądu jednego kursu
import subprocess,os
for c in sorted({q['dr'] for q in K.values()}):
    if TR.get(c):continue
    k=max((k for k,q in K.items() if q['dr']==c),key=lambda k:len(K[k]['s']));f=f'{H}kurs_{k}'
    if not os.path.exists(f):subprocess.run(['curl','-s','-m','20','-o',f,f"https://rozklad.mzk.ostroleka.pl/Trip/Index/{k}?busStopId={K[k]['s'][0][1]}&tIdCurr=0"])
    P={}
    for x in re.findall(r'<text ([^>]*bsi="[^>]*)>(.*?)</text>',rd(f),re.S):
        n=int(re.search(r'bsi="(\d+)"',x[0])[1]);p=P.setdefault(n,['',0])
        if 'text-time' in x[0]:h=re.search(r'(\d+):(\d+)',x[1]);p[1]=int(h[1])*60+int(h[2])
        else:p[0]=' '.join(re.sub(r'<[^>]*>|\s+',' ',re.sub(r'<tspan[^>]*text-notes.*?</tspan>','',x[1],flags=re.S)).split())
    TR[c]=[P[n] for n in sorted(P)];print('z kursu',c,len(TR[c]),TR[c][-1:])
key=lambda t:re.sub(r'[\s.]+','',t).lower();NR=C.defaultdict(list)
for i,q in ST.items():NR[key(q[0])].append(i)
bez=C.Counter();rozn=C.Counter()
# tablice nie mają przystanku końcowego: bierzemy go z trasy kierunku (najdalsza minuta albo ostatni bez minuty)
for k,q in K.items():
    T=TR[q['dr']];q['s'].sort();mam={key(ST[s][0]) for _,s in q['s']};l=max(T,key=lambda p:p[1]);z=T[-1]
    if z[1]==0 and key(z[0]) not in mam:l=z
    e=key(ST[q['s'][-1][1]][0])
    if key(l[0])==e:rozn['koniec już jest']+=1;continue
    m=next((p[1] for p in T if key(p[0])==e),None);d=l[1]-m if m and l[1]>m else 1
    c=[x for x in NR.get(key(l[0]),[]) if x!=q['s'][-1][1]]
    if not c or d>12:bez[l[0],d]+=1;continue
    q['s'].append((q['s'][-1][0]+d,c[0]));rozn['dodany']+=1
if __name__=='__main__':
    print('kursów',len(K),'dni',C.Counter(q['d'] for q in K.values()),DZ,'linie',sorted(LIN.values(),key=int));print('długość kursu',C.Counter(len(q['s'])-len(TR[q['dr']]) for q in K.values()).most_common(12));print('bez końca',bez.most_common(9),'końce',rozn.most_common());print('noty',C.Counter(n for q in K.values() for n in q['n']).most_common())
    q=K[min(K)];print(LIN[q['r']],q['d'],[(f'{t//60}:{t%60:02}',ST[s][0]) for t,s in q['s']][-6:])
