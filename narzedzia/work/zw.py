import sys,os,math,pickle,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs
from shapely import wkb
KX=111.32*math.cos(math.radians(52));F=pc.field
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment",filesystem=f,format='parquet')
x0,x1,y0,y1=113,119.5,-25.5,-16
t=D.to_table(filter=(F('bbox','xmin')<x1/KX+19.3)&(F('bbox','xmax')>x0/KX+19.3)&(F('bbox','ymin')<52-y0/111.32)&(F('bbox','ymax')>52-y1/111.32)&(F('subtype')=='rail'),columns=['class','subtype','names','geometry']).to_pylist()
o=[(r['class'],(r['names'] or {}).get('primary'),[(round((x-19.3)*KX,3),round(-(y-52)*111.32,3)) for x,y,*_ in wkb.loads(r['geometry']).coords]) for r in t]
pickle.dump(o,open('zw.pkl','wb'));print(len(o),{(a,b) for a,b,_ in o})
