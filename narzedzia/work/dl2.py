import subprocess,json,os,time
O='https://overpass-api.de/api/interpreter'
A='area["ISO3166-1"="PL"][admin_level=2]->.p;'
J={'pts':f'[out:json][timeout:170];{A}node(area.p)[railway~"^(junction|service_station|crossover|site|yard|spur_junction|stop|border)$"][name];out;',
'ways':f'[out:json][timeout:240][maxsize:1000000000];{A}way(area.p)[railway~"^(rail|narrow_gauge|light_rail|construction|disused|abandoned|proposed)$"][!service];out tags geom qt;',
'rel':f'[out:json][timeout:240][maxsize:1000000000];{A}rel(area.p)[type=route][route~"^(train|light_rail)$"];out body qt;',
'relrail':f'[out:json][timeout:240][maxsize:1000000000];{A}rel(area.p)[type=route][route="railway"];out body qt;'}
end=time.time()+1500
while J and time.time()<end:
  for k in list(J):
    f=f'ov/{k}.json'
    r=subprocess.run(['curl','-sS','--compressed','-A','rail-map-script/1.0','-m','280','-w','%{http_code}','--data-urlencode','data='+J[k],O,'-o',f+'.t'],capture_output=True,text=True)
    ok=False
    if r.stdout.strip()=='200':
      try:
        d=json.load(open(f+'.t'))
        if 'remark' in d: print(k,d['remark'],flush=True)
        else: os.rename(f+'.t',f); J.pop(k); ok=True; print(k,len(d['elements']),flush=True)
      except Exception as e: print(k,'bad',str(e)[:80],flush=True)
    elif r.stdout.strip()!='000': print(k,r.stdout,flush=True); time.sleep(15)
    time.sleep(4)
print('koniec',list(J))
