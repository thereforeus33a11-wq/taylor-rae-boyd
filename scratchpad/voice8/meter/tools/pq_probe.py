import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq
from httpfile import HttpFile
url = sys.argv[1]
f = HttpFile(url); pf = pq.ParquetFile(f)
md = pf.metadata
print('rows', md.num_rows, 'rgs', md.num_row_groups, 'size MB', round(f.size/1e6))
for i in range(min(md.num_row_groups, 3)):
    rg = md.row_group(i)
    print(i, rg.num_rows, round(rg.total_byte_size/1e6, 1), [ (rg.column(j).path_in_schema, round(rg.column(j).total_compressed_size/1e6,2)) for j in range(rg.num_columns)])
print('bytes fetched', f.nbytes)
