# pobiera strony rozkładu MPK Stargard: linie, a potem wszystkie tablice przystankowe (powoli, 3 naraz)
import re,os,sys,time,subprocess
from concurrent.futures import ThreadPoolExecutor
B='https://rozklady.mpkstargard.pl/';D=sys.argv[1]
def g(u):
    p=f'{D}/{u}'
    if os.path.exists(p) and os.path.getsize(p)>3000:return open(p,encoding='utf8',errors='replace').read()
    for i in range(3):
        r=subprocess.run(['curl','-s','-m','20','-o',p,'-w','%{http_code}',B+u],capture_output=True,text=True);time.sleep(.15)
        if r.stdout=='200':return open(p,encoding='utf8',errors='replace').read()
        time.sleep(2)
    print('BŁĄD',u,r.stdout);return ''
L=sorted(set(re.findall(r'linia-[^"/]+\.html',g('przystanki.html')+g('linia-2.html'))));print(len(L),L,flush=True)
U=set()
for l in L:
    s=g(l);r=set(re.findall(r'rozklad-[0-9A-Za-z_]+-\d+-\d+\.html',s));m=set(re.findall(r'linia-[^"/]*_\d{8}[^"/]*\.html|mapa\.html\?kat_route=[^"#]+',s));print(l,len(r),sorted(m)[:4],flush=True);U|=r
g('mapa.html')
with ThreadPoolExecutor(3) as e:list(e.map(g,sorted(U)))
print('GOTOWE',len(U))
