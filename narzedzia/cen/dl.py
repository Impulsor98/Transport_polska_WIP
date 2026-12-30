import sys,re,html,subprocess,urllib.parse as u
for f,i,o in (('j_mal',29141,'mw'),('j_mal',29142,'m1'),('j_mal',29144,'m3'),('j_pod',28109,'p1'),('j_pod',28111,'p3'),('j_pod',28108,'pw'),('j_kuj',30446,'k1'),('j_kuj',30447,'k2'),('j_kuj',30445,'kwt'),('i_pom',30614,'pom5'),('i_pom',30608,'pomw')):
    s=html.unescape(open(f+'.html').read());h=re.search(r'/media/%d/[^"]+'%i,s)[0]
    subprocess.Popen(['curl','-sSL','--globoff','-m','40','-A','Mozilla/5.0','-o',o+'.pdf','https://polregio.pl'+u.quote(u.unquote(h),safe='/()')])
