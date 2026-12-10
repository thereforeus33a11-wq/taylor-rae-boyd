"""Index the VCTK parquet mirror (sanchit-gandhi/vctk; VCTK 0.92 content, CC BY 4.0) by speaker without downloading audio.
Reads only the small metadata columns over HTTP range requests. Output: JSON {speaker: {age, gender, accent, region, comment, rows:[[shard, rg, idx_in_rg]]}}"""
import sys, os, json, collections
import concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq, requests
from httpfile import HttpFile
REPO = 'https://huggingface.co/datasets/sanchit-gandhi/vctk'
sib = requests.get('https://huggingface.co/api/datasets/sanchit-gandhi/vctk', timeout=60).json()
SHA = sib['sha']
shards = sorted(s['rfilename'] for s in sib['siblings'] if s['rfilename'].startswith('data/'))
def run(p):
    f = HttpFile(f'{REPO}/resolve/{SHA}/{p}'); pf = pq.ParquetFile(f)
    out = []
    for rg in range(pf.metadata.num_row_groups):
        t = pf.read_row_group(rg, columns=['speaker_id', 'age', 'gender', 'accent', 'region', 'comment', 'file', 'text']).to_pylist()
        for i, r in enumerate(t): out.append((p, rg, i, r))
    return p, out, f.nbytes
idx = {}; nb = 0
with cf.ThreadPoolExecutor(6) as ex:
    for p, out, b in ex.map(run, shards):
        nb += b
        for p_, rg, i, r in out:
            s = idx.setdefault(r['speaker_id'], {k: r[k] for k in ('age', 'gender', 'accent', 'region', 'comment')} | {'rows': []})
            s['rows'].append([p_, rg, i, r['file'], r['text']])
json.dump({'repo': REPO, 'revision': SHA, 'speakers': idx}, open(sys.argv[1], 'w'))
print('speakers', len(idx), 'MB fetched', round(nb / 1e6, 1))
