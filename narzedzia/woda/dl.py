import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,pickle,sys,time,collections as C
F=pc.field;t0=time.time();part=sys.argv[1]
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=base/type=water",filesystem=f,format='parquet')
if part=='pl':
    q=(F('bbox','xmin')<24.3)&(F('bbox','xmax')>14.0)&(F('bbox','ymin')<54.95)&(F('bbox','ymax')>48.95)&F('subtype').isin(['river','lake','reservoir','canal','water','human_made'])&((F('bbox','xmax')-F('bbox','xmin')>.004)|(F('bbox','ymax')-F('bbox','ymin')>.004))
else:
    q=(F('bbox','xmin')<25)&(F('bbox','xmax')>9.5)&(F('bbox','ymin')<60)&(F('bbox','ymax')>53.2)&(F('subtype')=='ocean')
o=[];n=C.Counter()
for b in D.scanner(filter=q,columns=['subtype','class','names','geometry','is_salt'],batch_size=20000).to_batches():
    for r in b.to_pylist(): o.append((r['subtype'],r['class'],(r['names'] or {}).get('primary'),r['geometry']));n[r['subtype'],r['class']]+=1
pickle.dump(o,open(part+'.pkl','wb'));print(part,len(o),round(time.time()-t0),n.most_common(25),sum(len(x[3]) for x in o)//10**6,'MB')
