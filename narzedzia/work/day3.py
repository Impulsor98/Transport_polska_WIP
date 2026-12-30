import pyarrow as pa,pyarrow.fs as fs,pyarrow.parquet as pq,numpy as np,json,time,threading,pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor
pa.set_cpu_count(3)
B=[(min(a[0],b[0])-.05,min(a[1],b[1])-.03,max(a[0],b[0])+.05,max(a[1],b[1])+.03) for a,b in json.load(open('miss.json'))]
S=fs.S3FileSystem(anonymous=True,region='us-west-2');lk=threading.Lock();out=open('day/ways.part','w');st=[0,0,0,time.time()]
F=[i for i in S.get_file_info(fs.FileSelector('daylight-openstreetmap/parquet/osm_features/release=v1.58/type=way')) if i.is_file]
def one(a):
    p,g=a
    for t in range(4):
        try: return work(p,g)
        except Exception as e: err=e;time.sleep(2)
    print('BŁĄD',p,g,err,flush=True)
def work(p,g):
    f=pq.ParquetFile(S.open_input_file(p),pre_buffer=True);rd=lambda c:f.read_row_group(g,columns=c,use_threads=False)
    x=rd(['min_lon','min_lat']);X=x['min_lon'].to_numpy();Y=x['min_lat'].to_numpy()
    m=np.zeros(len(X),bool)
    for b in B: m|=(X>b[0]-.12)&(X<b[2])&(Y>b[1]-.08)&(Y<b[3])
    ix=np.flatnonzero(m);n=0;w=0
    if len(ix):
        ks=rd(['tags.key_value.key'])['tags'].take(pa.array(ix));hit=[i for i,k in zip(ix.tolist(),ks.to_pylist()) if k and any((e['key'] if isinstance(e,dict) else e[0]) in('railway','disused:railway','abandoned:railway','construction:railway') for e in k)]
        if hit:
            w=1;r=rd(['id','tags','wkt']).take(pa.array(hit)).to_pylist()
            with lk:
                for q in r: q['tags']=dict(q['tags']);out.write(json.dumps(q)+'\n');n+=1
                out.flush()
    with lk:
        st[0]+=1;st[1]+=n;st[2]+=w
        if st[0]%40==0: print(st[0],'grup',st[1],'torów',st[2],'z geometrią',round(time.time()-st[3]),'s',flush=True)
with ThreadPoolExecutor(8) as ex:
    J=[j for l in ex.map(lambda i:[(i.path,g) for g in range(pq.ParquetFile(S.open_input_file(i.path)).metadata.num_row_groups)],F) for j in l]
    print('razem grup',len(J),flush=True);list(ex.map(one,J))
import os;out.close();os.rename('day/ways.part','day/ways.jsonl');print('GOTOWE',st,flush=True)
