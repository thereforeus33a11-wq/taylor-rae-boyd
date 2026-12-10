import fsspec, pyarrow.parquet as pq, sys, ssl, json
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
url = sys.argv[1]
with fs.open(url, 'rb', block_size=2**20) as fh:
    p = pq.ParquetFile(fh)
    print(p.schema_arrow)
    md = p.metadata
    print('rows', md.num_rows, 'rgs', md.num_row_groups, 'size', fs.size(url))
    print([md.row_group(i).num_rows for i in range(min(5, md.num_row_groups))])
    if len(sys.argv) > 2:
        cols = sys.argv[2].split(',')
        t = p.read_row_group(0, columns=cols).to_pylist()[:3]
        print(t)
