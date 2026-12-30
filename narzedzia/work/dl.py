import subprocess,json,os,time,sys
from concurrent.futures import ThreadPoolExecutor as T
os.makedirs('ov',exist_ok=True)
O='https://overpass-api.de/api/interpreter'
J={}
R='way[railway~"^(rail|narrow_gauge|light_rail|construction|disused|abandoned|proposed)$"][!service]'
ys=[49,50.5,51.5,52.5,53.5,54.9]; xs=[14.05,17,19,21,24.2]
for i in range(5):
  for j in range(4):
    J[f'w{i}{j}']=f'[out:json][timeout:180];{R}({ys[i]},{xs[j]},{ys[i+1]},{xs[j+1]});out tags geom qt;'
J['rel']='[out:json][timeout:180];rel[type=route][route~"^(train|railway|light_rail)$"](49,14.05,54.9,24.2);out body qt;'
def go(k):
  f=f'ov/{k}.json'
  if os.path.exists(f): return k,'have'
  for n in range(6):
    r=subprocess.run(['curl','-sS','-A','rail-map-script/1.0','-m','170','--data-urlencode','data='+J[k],O,'-o',f+'.t'],capture_output=True,text=True)
    try:
      d=json.load(open(f+'.t'))
      if 'remark' in d: raise ValueError(d['remark'])
      os.rename(f+'.t',f); return k,len(d['elements'])
    except Exception as e: err=(r.stderr or str(e))[:150]; time.sleep(4+3*n)
  return k,'FAIL '+err
with T(2) as p:
  for r in p.map(go,['rel']+[k for k in J if k!='rel']): print(*r,flush=True)
