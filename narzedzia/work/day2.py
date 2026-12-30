import pyarrow.fs as fs,pyarrow.parquet as pq,time
S=fs.S3FileSystem(anonymous=True,region='us-west-2')
F=[i for i in S.get_file_info(fs.FileSelector('daylight-openstreetmap/parquet/osm_features/release=v1.58/type=way')) if i.is_file]
print(len(F),sum(i.size for i in F)/1e9)
f=pq.ParquetFile(S.open_input_file(F[0].path),pre_buffer=True);m=f.metadata;r=m.row_group(0)
print(F[0].size/1e6,m.num_rows,m.num_row_groups,[(r.column(i).path_in_schema,r.column(i).total_compressed_size//1000,r.column(i).has_offset_index) for i in range(r.num_columns)])
for c in(['min_lon','min_lat'],['tags.key_value.key'],['wkt']):
    t=time.time();x=f.read_row_group(0,columns=c);print(c,len(x),round(time.time()-t,2))
