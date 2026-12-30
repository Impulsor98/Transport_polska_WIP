import sys,glob,os,re,json,numpy as np
from PIL import Image
os.environ['OMP_NUM_THREADS']='1'
import g2
from seg import rows
from rapidocr_onnxruntime import RapidOCR
i,n=int(sys.argv[1]),int(sys.argv[2]);O=RapidOCR(intra_op_num_threads=1,inter_op_num_threads=1);T=g2.learn()
def learn_more():
    # litery oznaczeń z tabliczki 099 (odczytane wzrokowo)
    K={683:'4.05, 5.13, 5.34, 6.15, 6.33, 6.53m, 7.13, 7.33m, 7.53w, 8.13, 8.33mf, 8.53, 9.13w, 9.33, 9.53, 10.13, 10.33,',1091:'5.34, 6.34, 7.34, 8.15, 8.45, 9.15, 9.45, 10.25k, 10.55k, 11.25k, 11.55k, 12.25k, 12.55k, 13.25k, 13.55k, 14.35k,'}
    N={}
    for y0,y1,b in rows('img/099-sd-dw-pkp.jpg'):
        if y0 in K:
            C=g2.comps(b);t=K[y0].replace(' ','');assert len(C)==len(t),(len(C),len(t));B=g2.basel(C)
            for z,c in zip(C,t):
                if c in 'mwfk':N.setdefault(c,[]).append(g2.feat(z,B))
    for c,v in N.items():T[c]=(np.mean([f[0] for f in v],0),*[np.mean([f[k] for f in v]) for k in(1,2,3)])
learn_more()
def ocr(im,y0,y1):
    a=np.asarray(im.crop((60,max(0,y0-8),1594,y1+8)));r=O(a,use_det=False,use_cls=False)[0];return r[0][1] if r else ''
def colour(a,y0,y1):
    p=a[y0:y1,66:900].reshape(-1,3).astype(int);R,G,B=p.T;o=''
    if ((B>180)&(R<90)&(G>120)).sum()>300:o+='W'
    if ((G>130)&(R<90)&(B<140)).sum()>300:o+='S'
    if ((R>200)&(G<60)&(B<60)).sum()>300:o+='N'
    return o
out={}
for f in sorted(glob.glob('img/*.jpg'))[i::n]:
    im=Image.open(f).convert('RGB');a=np.asarray(im);L=[]
    # nagłówki dni: kolorowe wiersze
    sat=(a.max(2).astype(int)-a.min(2)>90)&~((a[:,:,0]>200)&(a[:,:,1]>200));sat[:340]=0;sat[:,:66]=0;sat[:,900:]=0
    r=sat.sum(1)>3;ys=np.where(r)[0];g=np.split(ys,np.where(np.diff(ys)>3)[0]+1) if len(ys) else []
    for q in g:
        if len(q)>18:
            c=colour(a,q[0],q[-1]+1)
            if c:L.append([int(q[0]),'dni',c])
    for y0,y1,b in rows(f):
        if any(k=='dni' and abs(y-y0)<30 for y,k,*_ in L):continue
        s,w=g2.read(b,T);s2=re.sub(r'\s','',s);good=re.fullmatch(r'(\d{1,2}[.,]\d\d[a-zŁł]*[.,;]*)+',s2)
        if good and w<.36:L.append([int(y0),'godz',s2,w])
        else:L.append([int(y0),'txt',ocr(im,y0,y1),s2 if re.search(r'\d[.,]\d\d',s2) else ''])
    L.sort(key=lambda z:z[0]);out[os.path.basename(f)[:-4]]=L
json.dump(out,open(f'tab{i}.json','w'),ensure_ascii=False)
