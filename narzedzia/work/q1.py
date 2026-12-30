import pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.fs as fs, pyarrow.parquet as pq,time,os
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY') or None,tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in fs.S3FileSystem.__init__.__doc__ or 0 else fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY') or None)
R="overturemaps-us-west-2/release/2026-12-16.0"
F=pc.field
B=(F('bbox','xmin')<24.3)&(F('bbox','xmax')>14.0)&(F('bbox','ymin')<54.95)&(F('bbox','ymax')>48.95)
def t(n,p,flt):
    s=time.time()
    d=ds.dataset(f"{R}/{p}",filesystem=f,format='parquet')
    x=d.to_table(filter=flt); pq.write_table(x,n+'.parquet'); print(n,x.num_rows,x.column_names,round(time.time()-s),flush=True)
t('sta','theme=base/type=infrastructure',B&(F('subtype')=='transit'))
t('pl','theme=divisions/type=division_area',B&(F('country')=='PL')&F('subtype').isin(['country','region']))
t('seg','theme=transportation/type=segment',B&(F('subtype')=='rail'))
