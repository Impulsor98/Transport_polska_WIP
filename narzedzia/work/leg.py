import json,re
P=json.load(open('pts.json'));N=json.load(open('net.json'));O=json.load(open('b.json'))['elements'];X=json.load(open('osm.json'))
print('pts',[r for r in P if 'egionowo' in str(r)][:12])
print('net',[(x['n'],x['a']) for x in N['nodes'] if 'egionowo' in x['n']])
print('osm',[(e['tags'].get('name'),e['tags'].get('railway')) for e in O if 'egionowo' in e.get('tags',{}).get('name','')])
s=open('/home/user/mapa-kolejowa/data.js').read();print('data',re.findall(r'\["Legionowo[^\]]*\]',s))
# wszystkie czynne postoje z wykazu PLK, których nie ma na mapie
have={x['n'].lower() for x in N['nodes']}
norm=lambda t:re.sub(r'[^a-ząćęłńóśźż0-9]','',t.lower())
hn={norm(x) for x in have};miss={}
for r in P:
    if norm(str(r[3])) not in hn: miss.setdefault(r[3],[]).append((r[0],r[4],r[2],r[5]))
print(len(P),len(miss));[print(k,v) for k,v in miss.items() if any(q[3] for q in v)]
