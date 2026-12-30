import re,sys,html
s=open(sys.argv[1],errors='ignore').read()
for h,t in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',s,re.S):
    t=html.unescape(' '.join(re.sub('<[^>]+>','',t).split()))
    if re.search(sys.argv[2],h+t,re.I): print(' ',t[:70],'|',h[-150:])
