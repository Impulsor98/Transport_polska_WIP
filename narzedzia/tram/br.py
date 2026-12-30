import json,re,math
s=open('/home/user/mapa-kolejowa/trams.js').read();T=json.loads(s[s.index('self.TRAM=')+10:s.rindex(';')]);n=T['n'];st=T['st']
f=[i for i,x in enumerate(st) if x[0] in('Most Poniatowskiego','Rondo Waszyngtona','Berezyńska','Muzeum Narodowe') and x[3]==0]
for k,d in T['tracks'].items():
    a,b=[int(x)-n for x in k.split(',')]
    if a in f and b in f:
        x,y=round(st[a][1]*500),round(st[a][2]*500);p=[(x,y)];
        for i in range(0,len(d),2):x+=d[i];y+=d[i+1];p.append((x,y))
        p.append((round(st[b][1]*500),round(st[b][2]*500)));p0,p1=p[0],p[-1];L=math.dist(p0,p1)
        print(st[a][0],'->',st[b][0],'m:',[(round(((q[0]-p0[0])*(p1[0]-p0[0])+(q[1]-p0[1])*(p1[1]-p0[1]))/L*2),round(((q[0]-p0[0])*(p1[1]-p0[1])-(q[1]-p0[1])*(p1[0]-p0[0]))/L*2)) for q in p])
