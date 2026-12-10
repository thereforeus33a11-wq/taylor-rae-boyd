import fsspec, pyarrow.parquet as pq, json, sys, ssl, os
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
want = {'p301', 'p308', 'p310'}
shards = sys.argv[2:]
outdir = sys.argv[1]
meta = {}
for f in shards:
    url = 'https://huggingface.co/datasets/sanchit-gandhi/vctk/resolve/main/' + f
    with fs.open(url, 'rb', block_size=2**22) as fh:
        p = pq.ParquetFile(fh)
        for rg in range(p.metadata.num_row_groups):
            ids = p.read_row_group(rg, columns=['speaker_id', 'file']).to_pydict()
            if not any(s in want and fl.endswith('mic1.flac') for s, fl in zip(ids['speaker_id'], ids['file'])): continue
            t = p.read_row_group(rg, columns=['speaker_id', 'file', 'text', 'text_id', 'audio']).to_pylist()
            for r in t:
                if r['speaker_id'] in want and r['file'].endswith('mic1.flac'):
                    d = os.path.join(outdir, r['speaker_id']); os.makedirs(d, exist_ok=True)
                    fn = os.path.basename(r['file'])
                    open(os.path.join(d, fn), 'wb').write(r['audio']['bytes'])
                    meta[fn] = {'speaker': r['speaker_id'], 'text': r['text'], 'text_id': r['text_id'], 'shard': f}
            print(f[-30:], rg, len(meta), flush=True)
json.dump(meta, open(os.path.join(outdir, 'meta.json'), 'w'), indent=1)
