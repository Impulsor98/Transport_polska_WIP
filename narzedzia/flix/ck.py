import json,re,math
A='/home/user/mapa-kolejowa/';rd=lambda f:(lambda s:json.loads(re.sub(r',\s*([}\]])',r'\1',s[s.index('{'):s.rindex('}')+1])))(open(A+f).read().split('\nif(self')[0])
D=rd('data.js');X=rd('flix.js');R=rd('flixrj.js');n=X['n'];X_=lambda j:D['stations'][j] if j<len(D['stations']) else X['st'][j-n]
o=[];sh=0
for k,km in R['km'].items():
    a,b=map(int,k.split(','));A0,B0=X_(a),X_(b)
    if (A0[3]&32) or (B0[3]&32):continue
    p=[A0[1:3]];x,y=round(A0[1]*100),round(A0[2]*100)
    d=R['tracks'].get(k,[])
    for i in range(0,len(d),2):x+=d[i];y+=d[i+1];p.append([x/100,y/100])
    p.append(B0[1:3]);m=max(math.dist(u,v) for u,v in zip(p,p[1:]));L=sum(math.dist(u,v) for u,v in zip(p,p[1:]))
    if m>7 or abs(L-km)>.04*km+1:o.append((round(m,1),round(L),km,A0[0],B0[0]))
print(len(o),*sorted(o,reverse=True)[:25],sep='\n')
