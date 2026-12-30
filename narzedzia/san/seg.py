# wiersze i znaki z tabliczki: rzuty poziome, składowe spójne
import sys,glob,os,pickle,numpy as np
from PIL import Image
from scipy import ndimage as nd
def rows(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(int);g=im.min(2)
    lum=im.max(2) # żółte tło ma max=255, czarny tekst mały
    b=lum<110;b[:340]=0
    # ramki: długie linie
    for y in np.where(b.sum(1)>1200)[0]:b[y]=0
    b[:,:66]=0;b[:,1590:]=0
    r=b.any(1);l,n=nd.label(r);o=[]
    for s, in nd.find_objects(l):
        if s.stop-s.start<12:continue
        o.append((s.start,s.stop,b[s]))
    return o
if __name__=='__main__':
    for f in sys.argv[1:]:
        for y0,y1,b in rows(f):print(os.path.basename(f),y0,y1,int(b.sum()),np.where(b.any(0))[0][[0,-1]])
