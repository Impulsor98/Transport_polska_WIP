# rozklad.com (MZK Chojnice, MZK Ostrów Wlkp.): linie i tabliczki, powoli; rk_pobierz.py <klient> <katalog>
import re,os,sys,time,subprocess,urllib.parse as U
from concurrent.futures import ThreadPoolExecutor
KL,D=sys.argv[1:];B='https://rozklad.com/maps/';os.makedirs(D,exist_ok=True)
def g(u,n):
    p=f'{D}/{n}.html'
    if not(os.path.exists(p) and os.path.getsize(p)>2000):
        for i in range(3):
            c=subprocess.run(['curl','-sS','-m','25','--compressed','-o',p,'-w','%{http_code}',B+u],capture_output=True,text=True).stdout;time.sleep(.2)
            if c=='200':break
            time.sleep(3)
        else:print('BŁĄD',u,c);return ''
    return open(p,errors='replace').read()
a=g(f'index.php?IDKlienta={KL}&cmd=linie','linie');L=list(dict.fromkeys(re.findall(r'IDLinii=([^#"&]+)#linie',a)));print(L,flush=True);Q=[]
for l in L:
    t=g(f'index.php?IDKlienta={KL}&cmd=linie&IDLinii={l}','l_'+l.replace('/','-'))
    Q+=[(s,l) for s in dict.fromkeys(re.findall(r"getroz4\('([^']+)'",t))]
print(len(Q),flush=True)
with ThreadPoolExecutor(3) as e:list(e.map(lambda q:g(f'r7xp.php?IDKlienta={KL}&cmd=rozID&ID={U.quote(q[0])}&IDLinii={U.quote(q[1])}',f't_{q[1]}_{q[0]}'.replace('/','-')),Q))
print('GOTOWE')
