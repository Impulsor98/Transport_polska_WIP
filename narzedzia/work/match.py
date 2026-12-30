import openpyxl,json,re,unicodedata,collections as C,pyarrow.parquet as pq,math
from shapely import wkb
def nn(s):
    s=s.lower().replace('ł','l'); s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'\(.*?\)','',s); s=re.sub(r'\b(stacja|przystanek|osobowa|osobowy|pkp|st)\b','',s); return re.sub(r'[^a-z0-9]','',s)
O=C.defaultdict(list)
for e in json.load(open('b.json'))['elements']:
    t=e['tags']; c=e.get('center',e)
    if 'name' not in t: continue
    if t.get('station') in('subway','light_rail') and t.get('train')!='yes' : continue
    st='ok' if t.get('railway') in('station','halt') else 'dis' if any(k in t for k in('disused:railway','abandoned:railway')) else 'con'
    for n in {t['name'],t.get('uic_name',t['name']),t.get('old_name',t['name']),t.get('name:pl',t['name'])}: O[nn(n)].append((c['lon'],c['lat'],st,t['name']))
rows=[]
w=openpyxl.load_workbook('plk/N_ZAL_2.6_20262027_20261217081240.xlsx',read_only=True)
for r in list(w.worksheets[1].iter_rows(values_only=True))[7:]:
    if r[0] is None: continue
    rows.append((r[0].strip(),r[1],r[2],r[3].strip(),float(r[4]),bool(r[5]),bool(r[6]),r[8]))
json.dump(rows,open('pts.json','w'));json.dump(O,open('osm.json','w'))
A={r[3] for r in rows if r[5]};miss=[a for a in sorted(A) if nn(a) not in O]
print(len(rows),len({r[0] for r in rows}),'z peronem',len(A),'bez dopasowania',len(miss),miss[:80])
B={r[3] for r in rows if not r[5] and r[2] in('PO','ST','LPO','MPO')};m2=[a for a in B if nn(a) not in O];print('nieczynne',len(B),len(m2),m2[:30])
B={r[3] for r in rows if r[2] in('PODG','STTH','PGL','M')};m2=[a for a in B if nn(a) not in O];print('podg',len(B),len(m2))
