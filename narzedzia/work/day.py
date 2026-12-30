import pyarrow.fs as fs,pyarrow.parquet as pq
S=fs.S3FileSystem(anonymous=True,region='us-west-2')
I=S.get_file_info(fs.FileSelector('daylight-openstreetmap/parquet/osm_features/release=v1.58',recursive=True))
F=[i for i in I if i.is_file];print(len(F),sum(i.size for i in F)/1e9)
import collections as C
print(C.Counter(i.path.rsplit('/',1)[0].split('v1.58')[1] for i in F).most_common(20))
f=pq.ParquetFile(S.open_input_file(F[0].path));m=f.metadata;print(F[0].path,F[0].size/1e6,m.num_rows,m.num_row_groups);print(f.schema_arrow)
for g in range(min(3,m.num_row_groups)):
    r=m.row_group(g);print([(r.column(i).path_in_schema,r.column(i).total_compressed_size//1000,r.column(i).statistics and (str(r.column(i).statistics.min)[:20],str(r.column(i).statistics.max)[:20])) for i in range(r.num_columns)])
