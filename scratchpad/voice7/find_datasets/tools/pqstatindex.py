"""Speaker index from parquet footer statistics only (dataset sorted by speaker).
python -I pqstatindex.py <repo> <col> <out.json> [prefix]"""
import fsspec, pyarrow.parquet as pq, sys, ssl, json, urllib.request
import concurrent.futures as cf
repo, col, outp = sys.argv[1], sys.argv[2], sys.argv[3]
pref = sys.argv[4] if len(sys.argv) > 4 else ''
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
api = json.load(urllib.request.urlopen(urllib.request.Request(f'https://huggingface.co/api/datasets/{repo}'), context=ctx))
files = [s['rfilename'] for s in api['siblings'] if s['rfilename'].endswith('.parquet') and s['rfilename'].startswith(pref)]
print(len(files), 'files', flush=True)
def one(f):
    fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
    url = f'https://huggingface.co/datasets/{repo}/resolve/main/{f}'
    err = ''
    for a in range(3):
        try:
            with fs.open(url, 'rb', block_size=2**16) as fh:
                md = pq.ParquetFile(fh).metadata
                names = [md.schema.column(i).path for i in range(md.num_columns)]
                ci = names.index(col)
                out = []
                for rg in range(md.num_row_groups):
                    st = md.row_group(rg).column(ci).statistics
                    out.append([md.row_group(rg).num_rows, st.min if st else None, st.max if st else None])
                return f, out
        except Exception as e:
            err = str(e)[:200]
    return f, {'error': err}
res = {}
with cf.ThreadPoolExecutor(12) as ex:
    for i, (f, r) in enumerate(ex.map(one, files)):
        res[f] = r
        if i % 100 == 0: print(i, flush=True)
json.dump(res, open(outp, 'w'))
print('DONE', flush=True)
