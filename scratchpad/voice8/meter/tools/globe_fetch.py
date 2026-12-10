"""Fetch ~45 s per chosen GLOBE_V2 speaker (CC0-1.0; from Mozilla Common Voice 14) over HTTP range requests, for
youth-meter CALIBRATION ONLY. Usage: python -I globe_fetch.py <globe index.json> <dupes.json> <out_dir> <want.json: [spk,...]>
Writes <out_dir>/globe_<spk>.flac (16 kHz mono, clips joined with 0.35 s gaps, RMS-levelled) and globe_<spk>.json."""
import sys, os, json, time, hashlib, subprocess, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow.parquet as pq, soundfile as sf
from httpfile import HttpFile
BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/main/'
idx = json.load(open(sys.argv[1])); dupes = json.load(open(sys.argv[2]))['groups']; OUT = sys.argv[3]
want = json.load(open(sys.argv[4])); os.makedirs(OUT, exist_ok=True)
SR = 16000
dup_of = {s: g for g in dupes for s in g}
def sha(b): return hashlib.sha256(b).hexdigest()
def dec(b):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=b,
                       capture_output=True, check=True)
    y = np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.08
done = set()
for s in want:
    if os.path.exists(f'{OUT}/globe_{s}.json') or any(d in done for d in dup_of.get(s, [])): continue
    v = idx[s]; by = collections.defaultdict(float)
    for p, r, d in v['rows']: by[(p, r // 100)] += d
    (p, rg), _ = max(by.items(), key=lambda x: x[1])
    for a in range(4):
        try:
            f = HttpFile(BASE + p); pf = pq.ParquetFile(f)
            t = pf.read_row_group(rg, columns=['audio', 'speaker_id', 'transcript', 'duration', 'accent', 'age', 'gender']).to_pylist(); break
        except Exception:
            if a == 3: raise
            time.sleep(5)
    clips, prov, tot = [], [], 0.0
    for i, r in enumerate(t):
        if r['speaker_id'] != s or tot >= 45: continue
        b = r['audio']['bytes']; y = dec(b)
        if len(y) < 0.8 * SR: continue
        clips.append(y); tot += len(y) / SR
        prov.append({'shard': p, 'row': rg * 100 + i, 'orig_path': r['audio']['path'], 'transcript': r['transcript'],
                     'age': r['age'], 'gender': r['gender'], 'accent': r['accent'], 'sha256_original_flac': sha(b)})
    if not clips: continue
    gap = np.zeros(int(0.35 * SR)); x = np.concatenate([np.concatenate([c, gap]) for c in clips])
    fn = f'{OUT}/globe_{s}.flac'; sf.write(fn, np.clip(x, -1, 1).astype(np.float32), SR, format='FLAC', subtype='PCM_16')
    json.dump({'dataset': 'MushanW/GLOBE_V2 (from Mozilla Common Voice 14 English)', 'url': 'https://huggingface.co/datasets/MushanW/GLOBE_V2',
               'licence': 'CC0-1.0', 'licence_url': 'https://creativecommons.org/publicdomain/zero/1.0/',
               'licence_quote': 'license: cc0-1.0 (dataset card YAML)', 'speaker': s, 'labels': {'age': v['age'], 'gender': v['gender'], 'accent': v['acc']},
               'label_caveat': 'GLOBE_V2 age labels are self-reported in Common Voice for most speakers but model-predicted for some (voice7 found S_007685 relabelled); treat as weak evidence',
               'use': 'youth-meter calibration only (measurement); not a voice candidate', 'retrieved': time.strftime('%Y-%m-%d'),
               'bytes_fetched': f.nbytes, 'clips': prov, 'output': {'file': os.path.basename(fn), 'sha256': sha(open(fn, 'rb').read()), 'sec': round(len(x) / SR, 2)}},
              open(f'{OUT}/globe_{s}.json', 'w'), indent=1)
    done.add(s)
    print(s, v['age'][0], v['acc'][0][:20], len(clips), 'clips', round(tot, 1), 's', round(f.nbytes / 1e6), 'MB', flush=True)
