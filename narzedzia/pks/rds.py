import pyarrow.dataset as ds,pyarrow.compute as pc,pyarrow.fs as fs,os,math,pickle,sys,time,concurrent.futures as CF
from shapely import wkb
KX=111.32*math.cos(math.radians(52));F=pc.field
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt')
D=ds.dataset("overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment",filesystem=f,format='parquet')
B=dict(piotrkow=(13,33,55,73),stargard=(-302,-275,-160,-138),sandomierz=(157,181,138,155),slupsk=(-164,-144,-283,-265),kalisz=(-125,-30,-10,75),nova=(-47,316,-267,-22),beskid=(-35,6,216,262),lka=(-32,82,-1,100),swiecki=(-86,-37,-186,-138),sroda=(-152,-122,-40,-1),jaslo=(138,166,237,264),lomza=(185,194,-137,-125),swin=(-350,-330,-217,-203),lublin=(207,241,65,104),bydgoszcz=(-105,-64,-149,-104),olsztyn=(66,98,-212,-189),elblag=(0,22,-253,-234),koszalin=(-224,-203,-256,-233),zamosc=(256,291,116,156),augustow=(245,260,-210,-201),bielskp=(259,274,-92,-80),swiecie=(-71,-53,-163,-147),zabki=(117,131,-37,-25),siedlce=(191,227,-32,-5),gpa=(58,116,-42,11),wodz=(-77,-44,209,236))
k=sys.argv[1];x0,x1,y0,y1=B[k];t0=time.time()
t=D.to_table(filter=(F('bbox','xmin')<x1/KX+19.3)&(F('bbox','xmax')>x0/KX+19.3)&(F('bbox','ymin')<52-y0/111.32)&(F('bbox','ymax')>52-y1/111.32)&(F('subtype')=='road')&F('class').isin(['motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street']+(['service'] if k in('lublin','bydgoszcz','olsztyn','lomza','swin','jaslo','beskid','sroda','elblag','koszalin','zamosc','augustow','bielskp','swiecie','zabki','wodz','sandomierz','piotrkow','stargard') else [])),columns=['class','geometry'])
o=[(c,[((x-19.3)*KX,-(y-52)*111.32) for x,y,*_ in wkb.loads(g).coords]) for c,g in zip(t['class'].to_pylist(),t['geometry'].to_pylist())]
pickle.dump(o,open(f'osm/{k}.pkl','wb'));print(k,len(o),round(time.time()-t0))
