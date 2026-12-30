# ZKM Lębork: strony linii i przystanków (powoli)
import re,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor
B='https://zkm.lebork.pl'
def f(u):
    p='leb/'+u.strip('/').replace('/','_')+'.html'
    if not(os.path.exists(p) and os.path.getsize(p)>3000):
        r=subprocess.run(['curl','-sS','-m','25','--compressed','-o',p,'-w','%{http_code}',B+u],capture_output=True,text=True).stdout;time.sleep(.15)
        if r!='200':print('BŁĄD',u,r)
    return open(p,errors='replace').read()
a=f('/rozklad-jazdy/');b=f('/rozklad-jazdy/przystanki/')
L=sorted(set(re.findall(r'/rozklad-jazdy/linia-\d+\w*/',a)));P=sorted(set(re.findall(r'/rozklad-jazdy/przystanki/[\w-]+/',b)))
with ThreadPoolExecutor(3) as e:list(e.map(f,L+P))
K=sorted({u for l in L for u in re.findall(r'/rozklad-jazdy/linia-\d+\w*/[\w-]+/',f(l))})
with ThreadPoolExecutor(3) as e:list(e.map(f,K))
print('GOTOWE',len(L),len(P),len(K))
