"""Print parquet layout of one GLOBE_V2 shard over HTTP range requests (no audio download)."""
import sys, io, requests, pyarrow.parquet as pq
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
from httpfile import HttpFile
f = HttpFile('https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/main/' + sys.argv[1])
pf = pq.ParquetFile(f)
md = pf.metadata
print('size', f.size, 'rows', md.num_rows, 'row_groups', md.num_row_groups, 'cols', md.num_columns)
print(pf.schema_arrow)
for i in range(min(md.num_row_groups, 50)):
    rg = md.row_group(i)
    cs = [(rg.column(j).path_in_schema, rg.column(j).total_compressed_size, rg.column(j).data_page_offset, rg.column(j).has_offset_index if hasattr(rg.column(j),'has_offset_index') else None) for j in range(rg.num_columns)]
    print(i, rg.num_rows, cs)
print('requests', f.nreq)
