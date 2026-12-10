import fsspec, pyarrow.parquet as pq, sys, ssl
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
with fs.open(sys.argv[1], 'rb', block_size=2**16) as fh:
    p = pq.ParquetFile(fh); md = p.metadata
    names = [md.schema.column(i).path for i in range(md.num_columns)]
    ci = names.index(sys.argv[2])
    for rg in range(min(8, md.num_row_groups)):
        st = md.row_group(rg).column(ci).statistics
        print(rg, md.row_group(rg).num_rows, st and (st.min, st.max))
