import subprocess,json,time
q='[out:json][timeout:120];area["ISO3166-1"="PL"][admin_level=2]->.p;way(area.p)[railway=construction];out tags geom;'
for i in range(160):
    r=subprocess.run(['curl','-sS','--compressed','-A','rail-map-script/1.0','-m','130','-w','%{http_code}','--data-urlencode','data='+q,'https://overpass-api.de/api/interpreter','-o','ov/con.t'],capture_output=True,text=True)
    if r.stdout=='200':
        try:
            d=json.load(open('ov/con.t'))
            if 'remark' not in d: json.dump(d,open('ov/con.json','w'));print('OK',i,len(d['elements']));break
        except Exception as e: print(e)
    elif r.stdout!='000': print(r.stdout,flush=True);time.sleep(20)
    time.sleep(3)
