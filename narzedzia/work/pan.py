import json,pickle,sys
from shapely.geometry import LineString,box
from shapely.strtree import STRtree
from PIL import Image,ImageDraw
from dev import pts
d=json.load(open('dd.json'));S=d['st'];R=[r for r in pickle.load(open('pl.pkl','rb')) if len(r[2])>1];T=STRtree([LineString(r[2]) for r in R]);fx=json.load(open('fix.json'));W=460
K=sys.argv[1].split('/');im=Image.new('RGB',(W*4,W*((len(K)+3)//4)),'white')
for n,k in enumerate(K):
    a,b,p=pts(k,d['tr'][k]);q=p+[tuple(t) for t in fx.get(k,[])];x0=min(t[0] for t in q);x1=max(t[0] for t in q);y0=min(t[1] for t in q);y1=max(t[1] for t in q);s=max(x1-x0,y1-y0)*1.15;cx,cy=(x0+x1)/2,(y0+y1)/2
    t=Image.new('RGB',(W,W),'white');g=ImageDraw.Draw(t);f=lambda q:((q[0]-cx)/s*W+W/2,(q[1]-cy)/s*W+W/2)
    for i in T.query(box(cx-s/2,cy-s/2,cx+s/2,cy+s/2)):
        r=R[i];g.line([f(z) for z in r[2]],fill={'standard_gauge':'black','unknown':'orange'}.get(r[0],'#ccc'),width=1)
    g.line([f(z) for z in p],fill='green',width=3)
    if k in fx:g.line([f(z) for z in fx[k]],fill='blue',width=3)
    for i in(a,b):z=f(S[i][1:3]);g.ellipse((z[0]-5,z[1]-5,z[0]+5,z[1]+5),outline='red',width=2)
    g.text((5,5),f'{S[a][0]} - {S[b][0]} {s:.1f} km'.encode('ascii','replace').decode(),fill='red');g.rectangle((0,0,W-1,W-1),outline='gray');im.paste(t,(n%4*W,n//4*W))
im.save('pan.png')
