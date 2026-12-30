import json,re
from PIL import Image,ImageDraw
A='/home/user/mapa-kolejowa/';rd=lambda f:(lambda s:json.loads(re.sub(r',\s*([}\]])',r'\1',s[s.index('{'):s.rindex('}')+1])))(open(A+f).read().split('\nif(self')[0])
D=rd('data.js');X=rd('flix.js');R=rd('flixrj.js');n=X['n'];XY=lambda j:(D['stations'][j] if j<len(D['stations']) else X['st'][j-n])
im=Image.new('RGB',(1400,1200),'white');d=ImageDraw.Draw(im);T=lambda x,y:((x+500)*1.42,(y+400)*1.42)
for b in D['border']:d.line([T(*p[:2]) for p in b],fill='#999',width=2)
for k in R['km']:
    a,b=map(int,k.split(','));p=[XY(a)[1:3]];x,y=round(p[0][0]*100),round(p[0][1]*100);t=R['tracks'].get(k,[])
    for i in range(0,len(t),2):x+=t[i];y+=t[i+1];p.append([x/100,y/100])
    p.append(XY(b)[1:3]);d.line([T(*q) for q in p],fill='#c33' if (XY(a)[3]|XY(b)[3])&32 else '#292',width=1)
im.save('dr.png')
