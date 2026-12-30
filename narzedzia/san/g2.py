# wzorce znaków wycięte z tabliczki 010, której treść odczytano wzrokowo; potem to samo pismo na pozostałych
import sys,glob,os,re,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
from seg import rows
def comps(b):
    l,n=nd.label(b,structure=np.ones((3,3)));o=[]
    for k,s in enumerate(nd.find_objects(l)):
        m=l[s]==k+1
        if m.sum()>=8:o.append([s[1].start,s[1].stop,s[0].start,s[0].stop,m])
    o.sort(key=lambda z:z[0]);return o
def nm(m):return np.asarray(Image.fromarray((m*255).astype('uint8')).resize((20,28),Image.BILINEAR))/255.
K={491:'6.41, 7.21, 7.41, 8.01, 8.21, 8.41, 9.01, 9.21, 9.41, 10.01, 10.21, 10.41, 11.01, 11.21, 11.41, 12.01, 12.21, 12.41,',
531:'13.01, 13.21, 13.41, 14.01, 14.21, 14.41, 15.01, 15.21, 15.41, 16.01.',
645:'3.49, 4.44, 5.09, 5.34, 6.24, 6.46, 7.11, 7.26, 7.46x, 8.11, 8.31, 8.51, 9.11, 9.31x, 9.51, 10.11, 10.31, 10.51,',
725:'16.11, 16.31, 16.56, 17.25, 17.55, 18.25, 18.55, 19.25, 19.55, 20.30, 21.09, 22.19.',
839:'6.41, 7.36pz, 8.14o, 8.26z, 9.09u, 9.29n, 10.49n, 12.39u, 13.36n, 14.26, 15.13u, 15.19, 15.49u, 16.15.',
1180:'8.13, 9.23, 10.33, 11.43Ł, 13.13, 14.23, 15.23Ł.'}
def feat(z,base):return nm(z[4]),(z[3]-z[2]),(z[1]-z[0]),base-z[3]
def basel(C):
    v=[z[3] for z in C if z[3]-z[2]>19];return float(np.median(v)) if v else None
def learn():
    T={}
    for y0,y1,b in rows('img/010-wd-brama-opatowska.jpg'):
        if y0 in K:
            C=comps(b);t=K[y0].replace(' ','');assert len(C)==len(t),(y0,len(C),len(t));B=basel(C)
            for z,c in zip(C,t):T.setdefault(c,[]).append(feat(z,B))
    return {c:(np.mean([f[0] for f in v],0),*[np.mean([f[i] for f in v]) for i in(1,2,3)]) for c,v in T.items()}
def read(b,T):
    C=comps(b);B=basel(C)
    if B is None:return '',9
    s='';w=0;lx=None
    for z in C:
        f=feat(z,B);d=sorted((abs(f[0]-t[0]).mean()+.05*abs(f[1]-t[1])+.05*abs(f[2]-t[2])+.03*abs(f[3]-t[3]),c) for c,t in T.items())
        if lx is not None and z[0]-lx>6:s+=' '
        lx=z[1];s+=d[0][1] if d[0][0]<.32 else '?';w=max(w,d[0][0])
    return s,round(w,2)
if __name__=='__main__':
    T=learn()
    for f in sys.argv[1:]:
        print('##',os.path.basename(f))
        for y0,y1,b in rows(f):
            s,w=read(b,T)
            if s.count('?')<=max(1,.12*len(s)) and re.search(r'\d\.\d\d',s):print(y0,s,w)
            else:print(y0,'~',s[:14])
