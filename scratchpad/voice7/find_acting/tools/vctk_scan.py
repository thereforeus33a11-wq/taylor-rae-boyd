import fsspec, pyarrow.parquet as pq, json, sys
files = json.load(open(sys.argv[1]))
import ssl
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
out = {}
for f in files:
    url = 'https://huggingface.co/datasets/sanchit-gandhi/vctk/resolve/main/' + f
    with fs.open(url, 'rb', block_size=2**20) as fh:
        p = pq.ParquetFile(fh)
        t = p.read(columns=['speaker_id', 'age', 'gender', 'accent', 'region', 'file'])
        d = t.to_pydict()
        spk = {}
        for s, a, g, ac, r, fl in zip(d['speaker_id'], d['age'], d['gender'], d['accent'], d['region'], d['file']):
            x = spk.setdefault(s, {'age': a, 'gender': g, 'accent': ac, 'region': r, 'n': 0, 'mic': set()})
            x['n'] += 1; x['mic'].add(fl.split('_')[-1].split('.')[0])
        for s, x in spk.items(): x['mic'] = sorted(x['mic'])
        out[f] = {'rows': p.metadata.num_rows, 'row_groups': p.metadata.num_row_groups, 'speakers': spk}
        print(f.split('/')[-1][:20], p.metadata.num_rows, p.metadata.num_row_groups, {s: (x['accent'], x['region'], x['gender'], x['age'], x['n']) for s, x in spk.items() if x['accent'] == 'American'}, list(spk)[:3], list(spk)[-2:], flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
