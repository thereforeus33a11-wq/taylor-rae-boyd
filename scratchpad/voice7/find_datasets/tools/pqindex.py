"""Index speakers in HF parquet shards without downloading audio.
python -I pqindex.py <repo> <speaker_col> <out.json> [prefix_filter] [extra_col]"""
import fsspec, pyarrow.parquet as pq, sys, ssl, json, urllib.request
import concurrent.futures as cf
repo, col, outp = sys.argv[1], sys.argv[2], sys.argv[3]
pref = sys.argv[4] if len(sys.argv) > 4 else ''
extra = sys.argv[5].split(',') if len(sys.argv) > 5 else []
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
api = json.load(urllib.request.urlopen(urllib.request.Request(f'https://huggingface.co/api/datasets/{repo}'), context=ctx))
files = [s['rfilename'] for s in api['siblings'] if s['rfilename'].endswith('.parquet') and s['rfilename'].startswith(pref)]
print(len(files), 'files', flush=True)
def one(f):
    fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
    url = f'https://huggingface.co/datasets/{repo}/resolve/main/{f}'
    for a in range(3):
        try:
            with fs.open(url, 'rb', block_size=2**16) as fh:
                p = pq.ParquetFile(fh)
                res = []
                for rg in range(p.metadata.num_row_groups):
                    t = p.read_row_group(rg, columns=[col] + extra).to_pydict()
                    cnt = {}
                    for i, s in enumerate(t[col]):
                        k = str(s)
                        x = cnt.setdefault(k, {'n': 0})
                        x['n'] += 1
                        for e in extra:
                            if isinstance(t[e][i], (int, float)): x[e] = x.get(e, 0) + t[e][i]
                            else: x.setdefault(e, t[e][i])
                    res.append(cnt)
                return f, res
        except Exception as e:
            err = str(e)
    return f, {'error': err}
out = {}
with cf.ThreadPoolExecutor(8) as ex:
    for i, (f, r) in enumerate(ex.map(one, files)):
        out[f] = r
        if i % 20 == 0: print(i, f, flush=True)
json.dump(out, open(outp, 'w'))
print('DONE', flush=True)
