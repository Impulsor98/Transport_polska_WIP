# Dopisuje numery wersji do plików na GitHub Pages, żeby przeglądarka po zmianie nie używała starych z pamięci.
# Użycie: python3 narzedzia/wersje.py źródłowy_index.html   (w katalogu repozytorium, po skopiowaniu wszystkich plików)
import sys,re,glob,hashlib,json
h=lambda *f:hashlib.sha1(b''.join(open(x,'rb').read() for x in f)).hexdigest()[:8]
s=open(sys.argv[1]).read();tags=re.findall(r'<script src="([^"?]+)"></script>',s);assert 'app.js' in tags
for f in tags: s=s.replace(f'<script src="{f}">',f'<script src="{f}?v={h(f)}">')
V={f:h(f) for f in sorted(glob.glob('*.js')) if f not in tags};V['bus']=h(*sorted(glob.glob('bus/*.js')))
i=s.index('<script src=');s=s[:i]+'<script>self.V='+json.dumps(V,separators=(',',':'))+'</script>\n'+s[i:]
open('index.html','w').write(s);print(len(tags),'skrypty na stronie,',V)
