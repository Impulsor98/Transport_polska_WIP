import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,pickle,sys,time,collections as C
F=pc.field;t0=time.time();part=sys.argv[1]
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
B='overturemaps-us-west-2/release/2026-12-16.0/theme=base/type='
D=ds.dataset(B+('land' if part[:3]=='las' else 'land_use'),filesystem=f,format='parquet')
x0,x1=(14.0,24.3) if part=='park' else [(14,16.6),(16.6,19.2),(19.2,21.8),(21.8,24.3)][int(part[3])]
q=(F('bbox','xmin')<x1)&(F('bbox','xmin')>=(x0 if x0>14 else 13.5))&(F('bbox','ymin')<54.95)&(F('bbox','ymax')>48.95)
if part=='park': q=q&(F('subtype').isin(['park','protected','horticulture'])|F('class').isin(['national_park','park','nature_reserve','garden','cemetery']))
else: q=q&(F('subtype')=='forest')&((F('bbox','xmax')-F('bbox','xmin')>.0012)|(F('bbox','ymax')-F('bbox','ymin')>.0008))
o=[];n=C.Counter()
for b in D.scanner(filter=q,columns=['subtype','class','names','geometry','source_tags'] if part=='park' else ['subtype','class','names','geometry'],batch_size=20000).to_batches():
    for r in b.to_pylist(): o.append((r['subtype'],r['class'],(r['names'] or {}).get('primary'),r['geometry'],dict(r.get('source_tags') or []) if part=='park' else None));n[r['subtype'],r['class']]+=1
pickle.dump(o,open(part+'.pkl','wb'));print(part,len(o),round(time.time()-t0),n.most_common(12),sum(len(x[3]) for x in o)//10**6,'MB')
