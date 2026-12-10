"""Download only the chosen speakers' clips from GLOBE_V2 (CC0) by parquet row group over HTTP range requests.
venv/bin/python -I tools/fetch.py <want.json: {speaker_id: max_seconds or null}> <out_dir>
Writes <out_dir>/<spk>/<shard>_<row>.flac (the FLAC bytes exactly as stored in the parquet) and <out_dir>/<spk>/meta.json."""
import sys, os, json, time, hashlib, collections
import concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq
from httpfile import HttpFile
BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/main/'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = json.load(open(os.path.join(HERE, 'work/index.json')))
want = json.load(open(sys.argv[1])); OUT = sys.argv[2]
tasks = collections.defaultdict(set)   # (shard, rg) -> speakers
for s, mx in want.items():
    if os.path.exists(f'{OUT}/{s}/meta.json'): continue
    by = collections.defaultdict(float)
    for p, r, d in idx[s]['rows']: by[(p, r // 100)] += d
    tot = 0.0
    for k, d in sorted(by.items(), key=lambda x: -x[1]):
        if mx is not None and tot >= mx: break
        tasks[k].add(s); tot += d

def run(k):
    p, rg = k
    for a in range(4):
        try:
            f = HttpFile(BASE + p); pf = pq.ParquetFile(f)
            t = pf.read_row_group(rg, columns=['audio', 'speaker_id', 'transcript', 'duration', 'accent', 'age', 'gender'])
            break
        except Exception as e:
            if a == 3: raise
            time.sleep(5)
    out = []
    for i, r in enumerate(t.to_pylist()):
        if r['speaker_id'] in tasks[k]:
            row = rg * 100 + i
            out.append({'spk': r['speaker_id'], 'shard': p, 'row': row, 'bytes': r['audio']['bytes'], 'orig_path': r['audio']['path'],
                        'transcript': r['transcript'], 'duration': r['duration'], 'accent': r['accent'], 'age': r['age'], 'gender': r['gender']})
    return k, out, f.nbytes

meta = collections.defaultdict(list); nb = 0
with cf.ThreadPoolExecutor(6) as ex:
    for k, out, b in ex.map(run, sorted(tasks)):
        nb += b
        for r in out:
            d = f"{OUT}/{r['spk']}"; os.makedirs(d, exist_ok=True)
            fn = f"{r['shard'].split('/')[-1].split('.')[0]}_{r['row']:04d}.flac"
            open(f'{d}/{fn}', 'wb').write(r.pop('bytes'))
            r['file'] = fn; meta[r['spk']].append(r)
for s, rows in meta.items():
    rows.sort(key=lambda r: (r['shard'], r['row']))
    json.dump({'speaker_id': s, 'dataset': 'MushanW/GLOBE_V2', 'licence': 'CC0-1.0', 'retrieved': time.strftime('%Y-%m-%d'),
               'clips': rows}, open(f'{OUT}/{s}/meta.json', 'w'), indent=1)
print('row groups', len(tasks), 'MB', round(nb / 1e6), 'speakers', len(meta))
