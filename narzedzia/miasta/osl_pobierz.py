# pobiera rozkład MZK Piotrków: strony przystanków, a potem tablice wszystkich linii (powoli, 3 naraz)
import re,os,sys,time,subprocess,html
from concurrent.futures import ThreadPoolExecutor
B='https://rozklad.mzk.ostroleka.pl';D=sys.argv[1]
def g(u,n):
    p=f'{D}/{n}'
    if os.path.exists(p) and os.path.getsize(p)>3000:return open(p,encoding='utf8',errors='replace').read()
    for i in range(3):
        r=subprocess.run(['curl','-s','-m','20','-o',p,'-w','%{http_code}',B+u],capture_output=True,text=True);time.sleep(.15)
        if r.stdout=='200':return open(p,encoding='utf8',errors='replace').read()
        time.sleep(2)
    print('BŁĄD',u,r.stdout);return ''
s=g('/BusStops','przystanki');N=sorted(set(re.findall(r'/BusStops/BusStop\?num=(\d+)',s)),key=int)
g('/BusStops/GetMapBusStopListJson?q=','mapa.json')
R=g('/Routes','linie');T=sorted(set(html.unescape(x) for x in re.findall(r"/Routes/Track/[^'\"]+",R)))
with ThreadPoolExecutor(3) as e:
    list(e.map(lambda u:g(u,'tr_'+'_'.join(re.findall(r'\d+',u))),T))
    P=list(e.map(lambda n:g(f'/BusStops/BusStop?num={n}',f'bs_{n}'),N))
    U=sorted({x for q in P for x in re.findall(r'stopId=(\d+)&amp;routeId=(\d+)&amp;dir=(\d)',q)},key=lambda x:[*map(int,x)])
    print(len(T),len(N),len(U),flush=True)
    list(e.map(lambda x:g('/Timetable?stopId=%s&routeId=%s&dir=%s'%x,'tt_%s_%s_%s'%x),U))
print('GOTOWE')
# kierunki, które są tylko w tablicach
K={}
for f in os.listdir(D):
    if f.startswith('tt_'):
        _,st,r,di=f.split('_')
        for a,b in re.findall(r'<span class="departure \w* ?(\d+)_(\d+)"',open(f'{D}/{f}',encoding='utf8').read()):K[a,b]=(r,di)
for (a,b),(r,di) in sorted(K.items()):g(f'/Routes/Track/{r}?dir={di}&dirId={a}&dirSubId={b}',f'tr_{r}_{di}_{a}_{b}')
print('kierunki',len(K))
