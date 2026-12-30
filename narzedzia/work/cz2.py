import json,re
t=open('/home/user/mapa-kolejowa/data.js').read();D=json.loads(re.sub(r',\s*([}\]])',r'\1',t[t.index('{'):t.rindex('}')+1]));S=D['stations']
i=[n for n,s in enumerate(S) if s[0].startswith('Czeremcha')];print([(S[n]) for n in i])
for l,st,n,ids in D['segs']:
    p=[a if a>=0 else -a-1 for a in ids]
    if set(p)&set(i): print(D['lines'][l][:2],st,D['notes'][n],[S[a][0] for a in p])
