"""Fetch a few mic1 utterances per chosen VCTK speaker from the parquet mirror (sanchit-gandhi/vctk = VCTK 0.92, CC BY 4.0)
over HTTP range requests, for youth-meter CALIBRATION ONLY (never as voice candidates).
Usage: python -I vctk_fetch.py <vctk_index.json> <out_dir> spk[:n] ...
Writes <out_dir>/vctk_<spk>_a.wav and _b.wav (16 kHz mono, utterances trimmed and joined with 0.35 s gaps) and
<out_dir>/vctk_<spk>.json (provenance: rows, file names, sha256 of each original FLAC as downloaded, sha256 of outputs).
Original FLACs are not kept (disk)."""
import sys, os, json, time, hashlib, subprocess, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow.parquet as pq
from httpfile import HttpFile
IDX = json.load(open(sys.argv[1])); OUT = sys.argv[2]
REPO, REV, SPK = IDX['repo'], IDX['revision'], IDX['speakers']
os.makedirs(OUT, exist_ok=True)
SR = 16000

def dec(b):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=b,
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)
    # trim leading/trailing silence: frames 20 ms, keep from first to last frame within 35 dB of the loudest
    n = int(0.02 * SR); e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in range(0, max(1, len(x) - n), n)])
    on = np.where(20 * np.log10(e / e.max()) > -35)[0]
    if len(on) == 0: return x[:0]
    a, b_ = max(0, on[0] * n - int(0.05 * SR)), min(len(x), (on[-1] + 1) * n + int(0.05 * SR))
    y = x[a:b_]
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.08

def write_wav(path, x):
    import soundfile as sf
    sf.write(path, np.clip(x, -1, 1).astype(np.float32), SR, format='FLAC', subtype='PCM_16')

def sha(b): return hashlib.sha256(b).hexdigest()

for arg in sys.argv[3:]:
    s, n = (arg.split(':') + ['30'])[:2]; n = int(n)
    if os.path.exists(f'{OUT}/vctk_{s}.json'): print('have', s); continue
    v = SPK[s]
    rows = [r for r in v['rows'] if r[3].endswith('mic1.flac')]
    by = collections.Counter((r[0], r[1]) for r in rows)
    got, prov, nb = [], [], 0
    for (p, rg), _ in by.most_common():
        if len(got) >= n: break
        for a in range(4):
            try:
                f = HttpFile(f'{REPO}/resolve/{REV}/{p}'); pf = pq.ParquetFile(f)
                t = pf.read_row_group(rg, columns=['speaker_id', 'file', 'text', 'audio']).to_pylist(); break
            except Exception as e:
                if a == 3: raise
                time.sleep(5)
        nb += f.nbytes
        for i, r in enumerate(t):
            if r['speaker_id'] == s and r['file'].endswith('mic1.flac') and len(got) < n:
                b = r['audio']['bytes']; y = dec(b)
                if len(y) < 0.8 * SR: continue
                got.append(y)
                prov.append({'shard': p, 'row_group': rg, 'index_in_row_group': i, 'file': r['file'], 'text': r['text'],
                             'sha256_original_flac': sha(b), 'sec_trimmed': round(len(y) / SR, 2)})
    gap = np.zeros(int(0.35 * SR)); half = (len(got) + 1) // 2
    outs = {}
    for tag, part in (('a', got[:half]), ('b', got[half:])):
        if not part: continue
        x = np.concatenate([np.concatenate([u, gap]) for u in part])
        fn = f'{OUT}/vctk_{s}_{tag}.flac'; write_wav(fn, x)
        outs[os.path.basename(fn)] = {'sha256': sha(open(fn, 'rb').read()), 'sec': round(len(x) / SR, 2), 'n_utts': len(part)}
    meta = {'dataset': 'VCTK 0.92 (CSTR, University of Edinburgh), via parquet mirror', 'mirror': REPO, 'mirror_revision': REV,
            'official': 'https://datashare.ed.ac.uk/handle/10283/3443', 'licence': 'CC BY 4.0',
            'licence_url': 'https://creativecommons.org/licenses/by/4.0/',
            'licence_quote': 'license:cc-by-4.0 (https://huggingface.co/api/datasets/CSTR-Edinburgh/vctk, the official VCTK loader card)',
            'speaker': s, 'age': v['age'], 'gender': v['gender'], 'accent': v['accent'], 'region': v['region'],
            'use': 'youth-meter calibration only (measurement); not a voice candidate', 'retrieved': time.strftime('%Y-%m-%d'),
            'bytes_fetched': nb, 'utterances': prov, 'outputs': outs}
    json.dump(meta, open(f'{OUT}/vctk_{s}.json', 'w'), indent=1)
    print(s, v['age'], v['accent'], v['region'], len(got), 'utts', round(nb / 1e6), 'MB fetched', flush=True)
