import json,pickle,sys
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
d=json.load(open('dd.json'));S=d['st'];R=pickle.load(open('zw.pkl','rb'));RL=[r for r in R if len(r[2])>1 and r[0] in('standard_gauge','unknown')]
G=[LineString(r[2]) for r in RL];T=STRtree(G)
def pts(k,v):
    a,b=map(int,k.split(','));m=1000;x,y=round(S[a][1]*m),round(S[a][2]*m);p=[tuple(S[a][1:3])]
    for i in range(0,len(v),2):x+=v[i];y+=v[i+1];p.append((x/m,y/m))
    return a,b,p+[tuple(S[b][1:3])]
if __name__=='__main__':
    out=[]
    for k,v in d['tr'].items():
        a,b=map(int,k.split(','))
        if a>=len(S) or b>=len(S) or S[a][3]&64:continue
        a,b,p=pts(k,v)
        if not all(113.1<x<119.4 and -25.4<y<-16.1 for x,y in p):continue
        L=LineString(p);n=max(2,int(L.length/.03));w=[(G[T.nearest(q)].distance(q),q) for q in(L.interpolate(i/n,normalized=True) for i in range(n+1))]
        m=max(w,key=lambda t:t[0]);out.append((round(m[0]*1000),S[a][0],S[b][0],(round(m[1].x,3),round(m[1].y,3)),round(L.length,2)))
    print(len(out))
    for o in sorted(out,reverse=True)[:12]:print(o)
    # tory w pobliżu odcinka
    from PIL import Image,ImageDraw
    x0,y0,x1,y1=114.7,-22,116.2,-19.7;Z=600;im=Image.new('RGB',(int((x1-x0)*Z),int((y1-y0)*Z)),'white');dr=ImageDraw.Draw(im)
    f=lambda q:((q[0]-x0)*Z,(q[1]-y0)*Z)
    for r in R:dr.line([f(q) for q in r[2]],fill={'standard_gauge':'black','tram':'#bbb'}.get(r[0],'orange'),width=2)
    for k in('213,214','212,213','104,214','214,223','213,223'):
        if k in d['tr']:dr.line([f(q) for q in pts(k,d['tr'][k])[2]],fill='green',width=4)
    for i in(213,214,223):q=f(S[i][1:3]);dr.ellipse((q[0]-7,q[1]-7,q[0]+7,q[1]+7),outline='red',width=3);dr.text((q[0]+10,q[1]),S[i][0],fill='red')
    im.save('zw.png')
