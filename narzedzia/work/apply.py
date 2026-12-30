import re,json
s=open('data.pre.js').read();T=json.load(open('smooth.json'));i=s.index('"tracks":')
j=s.index('}',i)+1
s=s[:i]+'"tracks":{\n'+',\n'.join(f'"{k}":{json.dumps(v,separators=(",",":"))}' for k,v in T.items())+'}'+s[j:]
open('/home/user/mapa-kolejowa/data.js','w').write(s)
