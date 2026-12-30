# pobiera rozkład MZK Przemyśl: linie, przystanki, tablice i przebieg każdego kursu (powoli); prz.py <katalog> <ttId>
import json,os,sys,time,subprocess
from concurrent.futures import ThreadPoolExecutor
B='https://rozklad.km.kutno.pl/Home/';D,TT=sys.argv[1:]
def g(u,n):
    p=f'{D}/{n}.json'
    if not os.path.exists(p):
        for i in range(3):
            r=subprocess.run(['curl','-s','-m','20','-H','X-Requested-With: XMLHttpRequest','-w','\n%{http_code}',B+u+'&ttId='+TT],capture_output=True,text=True);time.sleep(.12);t,_,c=r.stdout.rpartition('\n')
            if c=='200':
                try:json.loads(t);open(p,'w').write(t);break
                except ValueError:pass
            time.sleep(2)
        else:print('BŁĄD',u,c);return None
    return json.load(open(p))
g('GetMapBusStopList?a=1',TT+'_stops');L=g('GetRouteList?a=1',TT+'_routes')[0];L=list(zip(L[::2],L[1::2]));print(L)
with ThreadPoolExecutor(3) as e:
    Tr=dict(zip([l for l,_ in L],e.map(lambda l:g(f'GetTracks?routeId={l[0]}&transits=1',f'{TT}_tr{l[0]}'),L)))
    # wystarczą przystanki, które razem pokrywają wszystkie odmiany trasy
    Q=[]
    for l,t in Tr.items():
        V=[{i for q in v[6] for i in q[:1]} for v in t[3]] if t[3] else []
        S=t[0];Q+=[(l,s[0]) for s in S]
    def one(q):return g(f'GetBusStopTimeTable?busStopId={q[1]}&routeId={q[0]}',f'{TT}_tt{q[0]}_{q[1]}')
    Q=sorted(set(Q));print(len(Q),'tablic',flush=True);K={}
    for q,d in zip(Q,e.map(one,Q)):
        for day in (d or [0,0,0,[]])[3]:
            for t in day[4]:K.setdefault(t[1],[q[0],set(),t[0]])[1].add(day[0])
    print(len(K),'kursów',flush=True);list(e.map(lambda t:g(f'GetTripTimeTable?tripId={t}',f'{TT}_k{t}'),K))
json.dump({k:[a,sorted(b),c] for k,(a,b,c) in K.items()},open(f'{D}/{TT}_kursy.json','w'));print('GOTOWE')
