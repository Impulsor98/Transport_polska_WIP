import sys,re;src=open('spr.py').read();src=src[:src.index('for k in sys.argv')];exec(src)
import collections as C
for k in sys.argv[1:]:
    s=open(f'/home/user/mapa-kolejowa/bus/{k}-rj.js').read();J=json.loads(s[s.index('{'):s.rindex('}')+1]);m=C.Counter()
    for ag,no,n,q,pt in J['runs']:
        for tm,l in pt:
            D=sum(dig[c] for c in tm) if isinstance(tm,str) else sum(tm);t=0
            for i in range(0,len(l),2):
                t+=l[i]
                if J['masks'][l[i+1]]>>1&1:m[t,t+D]+=1
    w=raw(PK[k]['feeds'][0],'20261230',[])[0];a=list((w-m).elements());b=(m-w)
    kind=C.Counter()
    for x,y in a:
        c=next(((x+i,y-j) for i in range(0,9) for j in range(0,9) if b[x+i,y-j]>0),None)
        if c:b[c]-=1;kind['krótszy o %d min na początku, %d na końcu'%(c[0]-x,y-c[1])]+=1
        else:kind['inne']+=1
    print(k,len(a),kind.most_common(6))
