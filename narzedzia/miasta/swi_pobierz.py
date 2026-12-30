# pobiera rozkład MPK Świdnica: położenia przystanków i tablicę każdej linii na każdym przystanku (powoli)
import re,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor
B='https://rozklad.mpk.swidnica.pl'
def f(u,p):
    if os.path.exists(p) and os.path.getsize(p)>2000:return
    for i in range(3):
        r=subprocess.run(['curl','-sS','-m','25','--compressed','-o',p,'-w','%{http_code}',B+u],capture_output=True,text=True).stdout;time.sleep(.1)
        if r=='200':return
        time.sleep(2)
    print('BŁĄD',u,r,flush=True)
t=open('swi.html',encoding='utf-8',errors='replace').read()
f('/inc/json/przystanki.json','swi/przystanki.json')
L=sorted(set(re.findall(r'href="/rozklad/(\d+)/(\d+)"',t)))
with ThreadPoolExecutor(3) as e:list(e.map(lambda q:f(f'/rozklad/{q[0]}/{q[1]}',f'swi/{q[0]}_{q[1]}.html'),L))
print('GOTOWE',len(L))
