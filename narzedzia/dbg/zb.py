import json,sys,glob
from collections import Counter
c=Counter()
lim=int(sys.argv[2]) if len(sys.argv)>2 else 3;skip=sys.argv[3].split(',') if len(sys.argv)>3 else []
for f in sorted(glob.glob(f'trasy_*_{sys.argv[1]}.json')):
    for b in json.load(open(f)):
        c[b[0]]+=1
        if b[0] in skip or c[b[0]]>lim:continue
        print('•',*[str(z)[:520] for z in b])
print(dict(c))
