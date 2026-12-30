# Tabela: numer kursu FlixBusa (trip_id) → kurs na mapie. Uruchom po każdej zmianie flixrj.js.
# Wpis: "linia|odjazd|czas jazdy", przesunięcie dnia, miejsca przystanków mapy w pełnej liście przystanków kursu
import pickle,json,csv,io,zipfile,sys,collections as C
S,T,L,cal=pickle.load(open('d.pkl','rb'));runs,*_=pickle.load(open('r.pkl','rb'))
s=open('/home/user/mapa-kolejowa/flixrj.js').read();F=json.loads(s[s.index('{'):s.rindex('}')+1])
z=zipfile.ZipFile('eu.zip');rn={r['route_id']:r['route_short_name'].replace('FlixBus','').strip() for r in csv.DictReader(io.TextIOWrapper(z.open('routes.txt'),'utf-8-sig'))}
G=C.defaultdict(list);key=C.Counter()
for no,_,ids,pt in F['runs']:
    for tm,v in pt:
        for s,m in zip(v[::2],v[1::2]):G[no,s].append((tm,m));key[no,s,sum(tm)]+=1
print('kursów mapy',sum(key.values()),'klucze powtórzone',[k for k,n in key.items() if n>1])
out={};bad=[]
for rt,ids,ar,dp,b,t in runs:
    no=rn[rt];hit=None;pos=[];x=0
    for i in ids: # miejsce w pełnej liście
        while L[t][x][1]!=i:x+=1
        pos.append(x);x+=1
    for a in range(len(ids)):
        t0=dp[a];s,dy=t0%1440,t0//1440;ms=sum(1<<(d+dy) for d in b if 0<=d+dy<31)
        for tm,m in G[no,s]:
            if not ms or ms&~m:continue
            ev=[0]
            for q in tm:ev.append(ev[-1]+q)
            sel=[a];n=1;N=len(tm)//2+1;c=a+1
            while n<=N and c<len(ids):
                if ar[c]-t0==ev[2*n-1] and (n==N or dp[c]-t0==ev[2*n]):sel.append(c);n+=1
                c+=1
                if n>N:break
            if n>N:hit=(f'{no}|{s}|{sum(tm)}',dy,[pos[c] for c in sel]);break
        if hit:break
    if hit:out[t]=hit
    elif any(0<=d+dp[0]//1440<31 for d in b):bad.append((no,t,len(ids)))
print('dopasowane',len(out),'z',len(runs),'bez',len(bad),bad[:8])
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'))
