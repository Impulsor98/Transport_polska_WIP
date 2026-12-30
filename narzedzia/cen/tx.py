import re,sys,html
s=open(sys.argv[1],errors='ignore').read();s=re.sub(r'<(script|style|header|nav|footer).*?</\1>','',s,flags=re.S)
t=html.unescape(re.sub(r'<[^>]+>','|',s));print(re.sub(r'[\s|]*\|[\s|]*','|',t)[:int(sys.argv[2])])
