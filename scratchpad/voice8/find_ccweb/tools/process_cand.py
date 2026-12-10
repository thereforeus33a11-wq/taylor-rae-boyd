"""Find the main female speaker in a long recording, measure her clean minutes, and cut:
  - a 20-30 s lineup sample (liveliest, cleanest runs; time order; source rate mono; -18 LUFS)
  - 2 extra ~30 s meter clips from other runs (for the youth meter median)
Usage: python process_cand.py <audio> <outdir> <id> [--sr 24000] [--min-f0 160] [--skip-start 0]
            [--only a-b,c-d] [--k K]
Needs: numpy, scipy, sklearn, sherpa_onnx, parselmouth (voice7 find_acting venv) + ffmpeg.
"""
import sys, os, json, subprocess, argparse, hashlib
import numpy as np, sherpa_onnx, parselmouth
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score

ap = argparse.ArgumentParser()
ap.add_argument('audio'); ap.add_argument('outdir'); ap.add_argument('id')
ap.add_argument('--sr', type=int, default=24000)
ap.add_argument('--min-f0', type=float, default=160)
ap.add_argument('--skip-start', type=float, default=0)
ap.add_argument('--only', default='')  # restrict analysis to time ranges "a-b,c-d" (s)
ap.add_argument('--k', type=int, default=0)
ap.add_argument('--sim', type=float, default=0.55)
ap.add_argument('--target', type=float, default=26.0)
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True)
MODEL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR, WIN, HOP = 16000, 1.5, 0.75


def decode(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


x = decode(a.audio, SR)
dur = len(x) / SR
ranges = []
if a.only:
    for r in a.only.split(','):
        s, e = r.split('-'); ranges.append((float(s), float(e)))

def in_ranges(t):
    if not ranges: return t >= a.skip_start
    return any(s <= t and t + WIN <= e for s, e in ranges)

n, h = int(WIN * SR), int(HOP * SR)
starts = list(range(0, len(x) - n, h))
rms = np.array([np.sqrt(np.mean(x[i:i + n] ** 2) + 1e-12) for i in starts])
thr = np.percentile(rms, 95) * 10 ** (-26 / 20)
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=MODEL, num_threads=4))
E, T, F0, F0SD, R = [], [], [], [], []
for j, i in enumerate(starts):
    t = i / SR
    if not in_ranges(t) or rms[j] < thr: continue
    seg = x[i:i + n]
    f0 = parselmouth.Sound(seg.astype(np.float64), SR).to_pitch(pitch_floor=75, pitch_ceiling=600).selected_array['frequency']
    v = f0[f0 > 0]
    if len(v) < 0.3 * len(f0): continue
    s = ext.create_stream(); s.accept_waveform(SR, seg); s.input_finished()
    e = np.array(ext.compute(s)); e /= np.linalg.norm(e) + 1e-9
    E.append(e); T.append(t); F0.append(float(np.median(v))); F0SD.append(float(np.std(12 * np.log2(v / np.median(v))))); R.append(rms[j])
E = np.stack(E); T = np.array(T); F0 = np.array(F0); F0SD = np.array(F0SD); R = np.array(R)
best = (None, 1, np.zeros(len(E), int))
for k in ([a.k] if a.k else range(2, 6)):
    if k < 2: break
    lab = AgglomerativeClustering(n_clusters=k, metric='cosine', linkage='average').fit_predict(E)
    sc = silhouette_score(E, lab, metric='cosine')
    if best[0] is None or sc > best[0]: best = (sc, k, lab)
sc, k, lab = best
clusters = []
for c in range(k):
    idx = np.where(lab == c)[0]
    clusters.append({'c': c, 'n': int(len(idx)), 'share': round(len(idx) / len(lab), 3), 'f0_med': round(float(np.median(F0[idx])), 1),
                     'minutes': round(len(idx) * HOP / 60, 2)})
fem = [c for c in clusters if c['f0_med'] >= a.min_f0]
main = max(fem or clusters, key=lambda c: c['n'])
idx = np.where(lab == main['c'])[0]
cen = E[idx].mean(0); cen /= np.linalg.norm(cen)
sim = E @ cen
keep = (sim >= a.sim) & (F0 >= a.min_f0 - 25)
# other-speaker windows: any voiced window not kept that is in another cluster with enough mass
other_t = T[~keep]
# runs of consecutive kept windows
order = np.argsort(T)
runs, cur = [], None
for j in order:
    if not keep[j]:
        if cur: runs.append(cur); cur = None
        continue
    if cur and T[j] - cur['end_t'] <= HOP + 1e-6:
        cur['end_t'] = T[j]; cur['idx'].append(j)
    else:
        if cur: runs.append(cur)
        cur = {'start_t': T[j], 'end_t': T[j], 'idx': [j]}
if cur: runs.append(cur)
for r in runs:
    r['start'] = float(r['start_t']); r['end'] = float(r['end_t'] + WIN)
    r['dur'] = r['end'] - r['start']
    ii = r['idx']
    r['f0sd'] = float(np.mean(F0SD[ii])); r['f0'] = float(np.median(F0[ii])); r['sim'] = float(np.mean(sim[ii]))
    # clean margin: nearest other-speaker window distance
    r['gap_other'] = float(np.min(np.abs(other_t - (r['start'] + r['end']) / 2))) if len(other_t) else 1e9
    # noise floor within run: 10th pct of 50 ms frame rms vs 90th pct
    seg = x[int(r['start'] * SR):int(r['end'] * SR)]
    fr = np.array([np.sqrt(np.mean(seg[i:i + 800] ** 2) + 1e-12) for i in range(0, len(seg) - 800, 800)])
    r['dyn_db'] = float(20 * np.log10(np.percentile(fr, 95) / np.percentile(fr, 10))) if len(fr) > 10 else 0
    del r['idx']
long_runs = [r for r in runs if r['dur'] >= 4.0]
minutes_main = round(float(keep.sum()) * HOP / 60, 2)
# rank runs for the lineup sample: liveliness + cleanliness, require dynamic range (no bed music)
for r in long_runs:
    r['score'] = r['f0sd'] / 3.0 + min(r['dyn_db'], 45) / 15.0 + r['sim'] * 2 + min(r['dur'], 12) / 12
cands = sorted([r for r in long_runs if r['dyn_db'] >= 25], key=lambda r: -r['score']) or sorted(long_runs, key=lambda r: -r['score'])
pick, tot = [], 0.0
for r in cands:
    if tot >= a.target: break
    d = min(r['dur'] - 0.4, 11.0)
    if d < 3: continue
    pick.append((r['start'] + 0.2, d)); tot += d
pick.sort()
used = set(p[0] for p in pick)
rest = [r for r in sorted(long_runs, key=lambda r: -r['score']) if (r['start'] + 0.2) not in used]

def build(out, segs, target):
    """concat segments at source rate, trim edges, 0.3 s gaps, loudnorm -18 LUFS"""
    tmpd = out + '.parts'; os.makedirs(tmpd, exist_ok=True)
    parts = []
    for i, (s, d) in enumerate(segs):
        p = os.path.join(tmpd, f'{i:03d}.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.2f}', '-t', f'{d:.2f}', '-i', a.audio, '-ac', '1', '-ar', str(a.sr),
                        '-af', 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse,apad=pad_dur=0.3',
                        '-c:a', 'pcm_s16le', p], check=True)
        parts.append(p)
    lst = os.path.join(tmpd, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    cat = os.path.join(tmpd, 'cat.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-t', str(target), '-c:a', 'pcm_s16le', cat], check=True)
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', cat, '-af', 'loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    af = (f"loudnorm=I=-18:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cat, '-af', af, '-ar', str(a.sr), '-ac', '1', '-c:a', 'pcm_s16le', out], check=True)
    for p in parts + [lst, cat]: os.remove(p)
    os.rmdir(tmpd)
    return hashlib.sha256(open(out, 'rb').read()).hexdigest()

res = {'id': a.id, 'audio': a.audio, 'duration_s': round(dur, 1), 'k': int(k), 'silhouette': None if sc is None else round(float(sc), 3),
       'clusters': clusters, 'main_cluster': main, 'minutes_main_speaker': minutes_main,
       'minutes_in_runs_ge4s': round(sum(r['dur'] for r in long_runs) / 60, 2), 'n_runs_ge4s': len(long_runs),
       'sample_segments': [[round(s, 2), round(d, 2)] for s, d in pick]}
if pick:
    out = os.path.join(a.outdir, f'{a.id}.wav')
    res['sample_wav'] = out; res['sample_sha256'] = build(out, pick, 30.0)
    res['sample_dyn_db'] = [round(r['dyn_db'], 1) for r in cands if (r['start'] + 0.2) in used]
mc = []
for j in range(2):
    segs, t2 = [], 0
    for r in rest[j::2]:
        if t2 >= 30: break
        d = min(r['dur'] - 0.4, 12); segs.append((r['start'] + 0.2, d)); t2 += d
    if t2 >= 15:
        segs.sort(); p = os.path.join(a.outdir, f'{a.id}_meter{j + 1}.wav')
        build(p, segs, 32.0); mc.append(p)
res['meter_clips'] = mc
res['runs_top'] = [{k2: (round(v, 2) if isinstance(v, float) else v) for k2, v in r.items() if k2 not in ('start_t', 'end_t')} for r in cands[:15]]
json.dump(res, open(os.path.join(a.outdir, f'{a.id}_proc.json'), 'w'), indent=1)
print(json.dumps({k2: res[k2] for k2 in ('id', 'duration_s', 'k', 'silhouette', 'clusters', 'minutes_main_speaker', 'minutes_in_runs_ge4s', 'sample_segments')}))
