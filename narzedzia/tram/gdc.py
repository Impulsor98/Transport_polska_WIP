import sys,os,math,pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs
from shapely import wkb
KX=111.32*math.cos(math.radians(52));F=pc.field
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment",filesystem=f,format='parquet')
x0,x1,y0,y1=(20.9985-19.3)*KX,(21.0045-19.3)*KX,-(52.2312-52)*111.32,-(52.2280-52)*111.32
t=D.to_table(filter=(F('bbox','xmin')<x1/KX+19.3)&(F('bbox','xmax')>x0/KX+19.3)&(F('bbox','ymin')<52-y0/111.32)&(F('bbox','ymax')>52-y1/111.32),columns=['class','subtype','names','geometry','subclass','road_flags','level_rules']).to_pylist()
for r in t:
    if r['subtype']!='road' or r['class'] in('footway','steps','path','pedestrian','cycleway'):continue
    print(r.get('subclass'),str(r.get('level_rules'))[:60],str(r.get('road_flags'))[:70],r['class'],(r['names'] or {}).get('primary'),[(round(y,5),round(x,5)) for x,y,*_ in wkb.loads(r['geometry']).coords])
