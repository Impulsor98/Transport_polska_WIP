import pyarrow.parquet as pq,struct,pickle,collections as C,json
W='../work/'
t=pq.read_table(W+'seg.parquet',columns=['class','geometry','bbox','names']);print(C.Counter(t['class'].to_pylist()))
def wkb(b):
    n=struct.unpack_from('<I',b,5)[0];v=struct.unpack_from(f'<{2*n}d',b,9);return list(zip(v[::2],v[1::2]))
o=[wkb(g) for c,g in zip(t['class'].to_pylist(),t['geometry'].to_pylist()) if c in('tram','light_rail')]
pickle.dump(o,open('tracks.pkl','wb'))
c=C.Counter((round(l[0][0]*2)/2,round(l[0][1]*2)/2) for l in o);print(len(o),c.most_common(40))
s=pq.read_table(W+'sta.parquet');print(s.column_names,C.Counter(s['class'].to_pylist()).most_common(12))
for r in s.to_pylist():
    b=r['bbox']
    if 18.65<b['xmin']<18.82 and 53.42<b['ymin']<53.54 and ('tram' in str(r.get('source_tags')) ): print(r['class'],(r['names']or{}).get('primary'),round(b['xmin'],4),round(b['ymin'],4),str(r.get('source_tags'))[:160])
