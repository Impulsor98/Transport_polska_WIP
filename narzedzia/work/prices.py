import re,json,math,collections as C,pdfplumber
from concurrent.futures import ProcessPoolExecutor as X
D='/sciezka/robocza/cen/';P='/home/user/mapa-kolejowa/'
num=lambda s:float(s.replace(' ','').replace(',','.'))
def band(txt,a=None,b=None,col=0,stop=None):
    t=open(D+txt).read()
    if a: t=t[t.index(a) if isinstance(a,str) else a:]
    o=[]
    for l in t.split('\n'):
        l=l.strip()
        m=re.match(r'(?:do\s+(\d+)|(\d+)\s*[-–]\s*(\d+)|(\d{1,3})(?=\s+\d+,\d\d))\s+(.*)',l)
        if not m: continue
        hi=int(m[1] or m[3] or m[4]);v=re.findall(r'\d+,\d\d',m[5])
        if len(v)<=col: continue
        if o and hi<=o[-1][0]: break
        o.append((hi,num(v[col])))
    return o
def page(a):
    f,n,k=a
    with pdfplumber.open(D+f) as p:
        pg=p.pages[n];tx=pg.extract_text() or '';cat='EIP' if 'Express InterCity Premium' in tx[:120] else 'EIC' if 'Express InterCity' in tx[:120] else ''
        if not cat: return []
        W=pg.extract_words(keep_blank_chars=True,x_tolerance=2);pr=re.compile(r'^\d+,\d\d$')
        if not pg.rects: return []
        x0=min(r['x0'] for r in pg.rects);seps=sorted({round(r['top'],1) for r in pg.rects if r['height']<2 and r['x0']<x0+5})
        rows=C.defaultdict(list)
        for w in W: rows[round(w['top'])].append(w)
        hx=[w['x0'] for w in W if w['text'].strip()=='do stacji'];hv=[w['x0'] for w in W if w['text'].strip()=='od stacji']
        tos=[];lab=[]
        for y,r in rows.items():
            r=[w for w in r if w['text'].strip()];ps=[w for w in r if pr.match(w['text'].strip())]
            tt=sorted((w for w in r if not pr.match(w['text'].strip())),key=lambda w:w['x0'])
            for w in tt: w['y']=(w['top']+w['bottom'])/2
            if ps:
                tos.append((ps[0]['top'],tt,num(min(ps,key=lambda w:w['x0'])['text'])))
        if not tos: return []
        tx0=hx[0]-40
        left=[w for w in W if tx0 and w['x0']<tx0 and w['text'].strip() and w['text'].strip() not in('od stacji','przejazd') and 'Ceny' not in w['text'] and 'Strona' not in w['text'] and w['top']>min(t for t,_,_ in tos)-6]
        out=[]
        for top,tt,v in tos:
            c=top+5;a0=max([s for s in seps if s<=c],default=0);b0=min([s for s in seps if s>c],default=1e9)
            L=[w['text'].strip() for w in sorted(left,key=lambda w:w['top']) if a0<=(w['top']+w['bottom'])/2<=b0]
            tt=[w for w in tt if w['x0']>=tx0+75];s2=sorted({round(r['top'],1) for r in pg.rects if r['height']<2 and r['x0']<tx0+20 and r['x1']>tx0+60})
            a1=max([q for q in s2 if q<=c],default=0);b1=min([q for q in s2 if q>c],default=1e9)
            to=[w['text'].strip() for w in sorted(W,key=lambda w:w['top']) if tx0<=w['x0']<tx0+75 and a1<=(w['top']+w['bottom'])/2<=b1 and w['text'].strip()]
            out.append((cat,' '.join(L),' '.join(to),tt[0]['text'].strip() if tt else '',v))
        return out
def rel(f):
    with pdfplumber.open(D+f) as p: n=len(p.pages)
    with X(4) as e: return [r for l in e.map(page,[(f,i,0) for i in range(n)],chunksize=6) for r in l]
if __name__=='__main__':
    base,promo=rel('ic.pdf'),rel('promo.pdf')
    json.dump([base,promo],open(D+'rel.json','w'),ensure_ascii=False)
    for n,l in(('baza',base),('promo',promo)): print(n,len(l),C.Counter(r[0] for r in l),'bez etykiety',sum(not r[1] or not r[2] for r in l),'stacji',len({r[1] for r in l}));print(sorted({r[1] for r in l})[:200])
