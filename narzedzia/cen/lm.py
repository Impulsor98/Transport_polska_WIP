import re,sys,html
s=open(sys.argv[1]).read();o={}
for h,t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',s,re.S):
    t=html.unescape(' '.join(re.sub('<[^>]+>','',t).split()))
    if '/media/' in h and t: o[int(h.split('/')[2])]=(html.unescape(h),t[:120])
for k in sorted(o)[-14:]: print(k,*o[k],sep=' | ')
