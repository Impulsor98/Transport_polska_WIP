import pyarrow as pa,pyarrow.fs as fs,pyarrow.parquet as pq,numpy as np,json,time,threading,sys
from concurrent.futures import ThreadPoolExecutor
pa.set_cpu_count(3);NM=json.load(open('nam.json'))
S=fs.S3FileSystem(anonymous=True,region='us-west-2');lk=threading.Lock();out=open('nodes.part','w');st=[0,0,time.time()]
F=[i for i in S.get_file_info(fs.FileSelector('daylight-openstreetmap/parquet/osm_features/release=v1.58/type=node')) if i.is_file]
key=lambda e:e['key'] if isinstance(e,dict) else e[0]
def one(a):
    p,g=a
    for t in range(4):
        try: return work(p,g)
        except Exception as e: err=e;time.sleep(2)
    print('BŁĄD',p,g,err,flush=True)
def work(p,g):
    f=pq.ParquetFile(S.open_input_file(p),pre_buffer=True);rd=lambda c:f.read_row_group(g,columns=c,use_threads=False)
    x=rd(['min_lon','min_lat']);X=x['min_lon'].to_numpy();Y=x['min_lat'].to_numpy()
    ix=np.flatnonzero((X>14.1)&(X<24.2)&(Y>49)&(Y<54.9));n=0
    if len(ix):
        T=rd(['tags'])['tags'].take(pa.array(ix)).to_pylist()
        with lk:
            for i,t in zip(ix.tolist(),T):
                t=dict((e['key'],e['value']) if isinstance(e,dict) else e for e in t or [])
                if any('railway' in k for k in t) and 'name' in t or 'place' in t and t.get('name') and any(t['name'] in m for m in NM):
                    out.write(json.dumps([float(X[i]),float(Y[i]),t],ensure_ascii=False)+'\n');n+=1
            out.flush()
    with lk:
        st[0]+=1;st[1]+=n
        if st[0]%40==0: print(st[0],st[1],round(time.time()-st[2]),'s',flush=True)
with ThreadPoolExecutor(12) as ex:
    J=[j for l in ex.map(lambda i:[(i.path,g) for g in range(pq.ParquetFile(S.open_input_file(i.path)).metadata.num_row_groups)],F) for j in l]
    print('grup',len(J),'plików',len(F),sum(i.size for i in F)/1e9,flush=True);list(ex.map(one,J))
import os;out.close();os.rename('nodes.part','nodes.jsonl');print('GOTOWE',st,flush=True)
