import pyarrow.parquet as pq, sys, os, json, glob
src, out = sys.argv[1], sys.argv[2]
keep = set(sys.argv[3].split(','))
meta = {}
for f in sorted(glob.glob(os.path.join(src, '*.parquet'))):
    t = pq.read_table(f).to_pylist()
    for r in t:
        if r['speaker'] not in keep: continue
        d = os.path.join(out, r['speaker']); os.makedirs(d, exist_ok=True)
        fn = os.path.basename(r['file']).replace('/', '_')
        open(os.path.join(d, fn), 'wb').write(r['audio']['bytes'])
        meta[r['speaker'] + '/' + fn] = {'text': r['text'], 'duration': r['duration'], 'shard': os.path.basename(f), 'file': r['file']}
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=0)
print(len(meta))
