"""Pick the best take per line and pack it (help venv, CPU).
Rule (in this order): WER <= 0.15; median F0 in the target 140-160 Hz (gate 120-165); no inner pause > 1.0 s, no clipping, edges <= 1.5 s;
then the most natural: highest no-reference quality estimate (SQUIM PESQ), ties broken by less warble (p95 step).
If every take misses the F0 window, the one closest to it wins at that step.
Writes picked/<VID>/l<i>_pick.wav (copies of the original takes), pack/<VID>/l01..l10.wav (24 kHz, -18 LUFS,
peak <= -1 dBFS), montage_all10.wav (0.6 s gaps), screen_excerpt.wav (lines 1, 4, 5, 10, 0.5 s gaps), pick.json, tar.
Usage: run11.sh help build_lowher/pod/pack_lh.py EVALNAME SETNAME VID"""
import json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf, librosa, pyloudnorm
sys.path.insert(0, '/workspace/taylor/voice11/build_lowher/pod')
from bl import RES, W
ev, sname, vid = sys.argv[1], sys.argv[2], sys.argv[3]
clips = json.load(open(f'{RES}/eval_{ev}.json'))['sets'][sname]['clips']
LO, HI = 140.0, 160.0
GLO, GHI = 120.0, 165.0


def key(m):
    f = m.get('f0_median', 0.0)
    miss = max(0.0, LO - f) + max(0.0, f - HI)
    pros = m['max_pause'] <= 1.0 and m['clip_runs'] == 0 and m['lead'] <= 1.5 and m['trail'] <= 1.5
    return (m['wer'] > 0.15, round(miss), not pros, -(m.get('sq_pesq') or 0.0), m.get('warble_p95') or 9)


by = {}
for m in clips: by.setdefault(m['line'], []).append(m)
best = {i: sorted(ms, key=key)[0] for i, ms in by.items()}
PK = f'{W}/picked/{vid}'; PA = f'{W}/pack/{vid}'
for d in (PK, PA): os.makedirs(d, exist_ok=True)
for f in os.listdir(PK): os.remove(os.path.join(PK, f))
mt = pyloudnorm.Meter(24000); mont, exc = [], []
for i in sorted(best):
    shutil.copy(best[i]['file'], f'{PK}/l{i}_pick.wav')
    w, sr = sf.read(best[i]['file'], dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != 24000: w = librosa.resample(w, orig_sr=sr, target_sr=24000, res_type='soxr_vhq')
    w = w * 10 ** ((-18 - mt.integrated_loudness(w)) / 20); pk = np.abs(w).max()
    if pk > 0.891: w = w * (0.891 / pk)
    sf.write(f'{PA}/l{i + 1:02d}.wav', w.astype(np.float32), 24000, subtype='PCM_16')
    mont += [w, np.zeros(int(0.6 * 24000), np.float32)]
    if i in (0, 3, 4, 9): exc += [w, np.zeros(int(0.5 * 24000), np.float32)]
sf.write(f'{PA}/montage_all10.wav', np.concatenate(mont[:-1]).astype(np.float32), 24000, subtype='PCM_16')
sf.write(f'{PA}/screen_excerpt.wav', np.concatenate(exc[:-1]).astype(np.float32), 24000, subtype='PCM_16')
out = {'vid': vid, 'eval': ev, 'set': sname, 'rule': __doc__, 'best': {str(i + 1): best[i] for i in sorted(best)},
       'wer_max': max(b['wer'] for b in best.values()), 'f0_mean_of_picked': round(float(np.mean([b['f0_mean'] for b in best.values()])), 1),
       'f0_median_of_line_medians': round(float(np.median([b['f0_median'] for b in best.values()])), 1),
       'lines_f0_outside_target_140_160': [i + 1 for i, b in best.items() if not LO <= b['f0_median'] <= HI],
       'lines_f0_outside_gate_120_165': [i + 1 for i, b in best.items() if not GLO <= b['f0_median'] <= GHI],
       'lines_wer_over_015': [i + 1 for i, b in best.items() if b['wer'] > 0.15]}
json.dump(out, open(f'{PA}/pick.json', 'w'), indent=1)
subprocess.run(f'cd {W}/pack && tar cf {W}/pack_{vid}.tar {vid} && sha256sum {W}/pack_{vid}.tar > {W}/pack_{vid}.tar.sha256', shell=True, check=True)
print(json.dumps({k: v for k, v in out.items() if k not in ('best', 'rule')}))
for i in sorted(best): print(i + 1, os.path.basename(best[i]['file']), best[i]['wer'], best[i]['f0_median'], best[i].get('sq_pesq'), best[i].get('warble_p95'))
print('PACK-DONE', vid, flush=True)
