import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvlib, pyarrow.parquet as pq
f = cvlib.HttpFile('https://huggingface.co/datasets/MushanW/GLOBE_V3/resolve/0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72/' + sys.argv[1])
pf = pq.ParquetFile(f); md = pf.metadata
print('size', f.size, 'rows', md.num_rows, 'rgs', md.num_row_groups); print(pf.schema_arrow)
rg = md.row_group(0); print([(rg.column(j).path_in_schema, rg.column(j).total_compressed_size) for j in range(rg.num_columns)])
t = pf.read_row_group(0, columns=[c for c in pf.schema_arrow.names if c != 'audio']).slice(0, 3).to_pylist(); print(t)
