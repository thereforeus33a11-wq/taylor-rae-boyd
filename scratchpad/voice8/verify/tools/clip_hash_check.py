"""Spot-check upstream clip hashes: sha256 of the stored audio bytes in the parquet rows the finders cited.
GLOBE_V2 (all sample clips of S_009193) and VCTK p339 (sample utterances). No audio decoded."""
import sys, os, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from range_checks import RangeFile
import pyarrow.parquet as pq
out = sys.argv[1]
prov = json.load(open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/lineup/LINEUP_PROVENANCE.json'))
V = {v['internal_id']: v for v in prov['voices']}
res = {}
# GLOBE
fr = V['globe_S_009193']['finder_record']
f = RangeFile('https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/ff1d667d02492b92f6c019c2c35b2db04e61a077/data/train-00009-of-00164.parquet')
p = pq.ParquetFile(f)
starts = []; b = 0
for g in range(p.num_row_groups): starts.append(b); b += p.metadata.row_group(g).num_rows
cache = {}; out_g = []
for c in fr['sample_clips']:
    r = c['row']; g = max(i for i, s in enumerate(starts) if s <= r)
    if g not in cache: cache[g] = p.read_row_group(g, columns=['audio', 'speaker_id']).to_pylist()
    row = cache[g][r - starts[g]]
    a = row['audio']; byts = a.get('bytes') if isinstance(a, dict) else None
    h = hashlib.sha256(byts).hexdigest() if byts else None
    out_g.append({'row': r, 'speaker': row['speaker_id'], 'recorded': c['sha256_flac'], 'computed': h, 'match': h == c['sha256_flac']})
    print('GLOBE', r, row['speaker_id'], h == c['sha256_flac'], flush=True)
res['globe'] = {'clips': out_g, 'bytes_fetched': f.fetched}
cache.clear()
# VCTK p339
fr = V['vctk_p339']['finder_record']
want = {u['file']: u['sha256'] for u in fr['sample_utterances']}
base = 'https://huggingface.co/datasets/sanchit-gandhi/vctk/resolve/73ef4ee7d49a6fed4ea1efd65f82b4c95faeb9de/'
out_v = []; fetched = 0
for shard, g in fr['row_groups_read']:
    f = RangeFile(base + shard); p = pq.ParquetFile(f)
    for row in p.read_row_group(g, columns=['audio', 'file', 'speaker_id']).to_pylist():
        if row['file'] in want:
            h = hashlib.sha256(row['audio']['bytes']).hexdigest()
            out_v.append({'file': row['file'], 'speaker': row['speaker_id'], 'match': h == want[row['file']]})
            print('VCTK', row['file'], row['speaker_id'], h == want[row['file']], flush=True)
    fetched += f.fetched
res['vctk_p339'] = {'wanted': len(want), 'checked': out_v, 'bytes_fetched': fetched}
json.dump(res, open(os.path.join(out, 'clip_hash_check.json'), 'w'), indent=1)
