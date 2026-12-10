"""Screen E1 draws: faster-whisper large-v3 word timestamps (e1_asr.py -> asr_words.json) + Praat F0
(blandness.voice_report, as msel.py). Usage (acc-env): e1_screen.py [raw dir]. Pass = WER <= 0.2 on L0+L1 and median F0 165-230 Hz.
Also finds the L0/L1 boundary (gap after "...now." before "Well") and writes l0/<id>.wav (full rate) for each draw,
with the L0-only F0. No ranking by BLANDNESS (stored for reference only). Writes e1/screen.json."""
import json, os, sys, glob, re, time, numpy as np, soundfile as sf, parselmouth
sys.path.insert(0, '/workspace/taylor/accent'); sys.path.insert(0, '/workspace/taylor/accent/e1')
import blandness as b
from wern import wer_of
from common_e1 import *
D = sys.argv[1] if len(sys.argv) > 1 else f'{E1}/raw'
OUT = f'{E1}/screen.json'; L0D = f'{E1}/l0'; os.makedirs(L0D, exist_ok=True)
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
ASRW = json.load(open(f'{E1}/asr_words.json'))
t0 = time.time()


def f0_of(path):
    s = parselmouth.Sound(path).convert_to_mono()
    r = b.voice_report(os.path.basename(path), [s])
    return (round(r['agg']['f0_median_hz'], 1), round(r['blandness'], 1)) if 'agg' in r else (None, None)


def norm(w): return re.sub(r"[^a-z]", '', w.lower())


for f in sorted(glob.glob(f'{D}/*.wav')):
    k = os.path.basename(f)[:-4]
    if k in res or k not in ASRW: continue
    a, sr = sf.read(f, dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    words = [tuple(w) for w in ASRW[k]]
    heard = ' '.join(w[0] for w in words)
    wer = round(wer_of(TEXT, heard), 3)
    wer0 = None
    # L0 / L1 boundary: the gap between "now" (end of L0) and "Well" (start of L1)
    cut = None
    for i in range(1, len(words)):
        if norm(words[i][0]) == 'well' and norm(words[i - 1][0]) in ('now', 'one', 'nowwell'):
            cut = (words[i - 1][2], words[i][1]); break
    if cut is None:   # fallback: the widest gap between 45 % and 85 % of the clip
        gaps = [(words[i][1] - words[i - 1][2], i) for i in range(1, len(words))
                if 0.45 * len(a) / sr < words[i][1] < 0.85 * len(a) / sr]
        if gaps:
            g, i = max(gaps); cut = (words[i - 1][2], words[i][1])
    f0, bland = f0_of(f)
    r = {'wer': wer, 'heard': heard, 'f0': f0, 'bland_ref_only': bland, 'dur': round(len(a) / sr, 2), 'sr': sr}
    if cut:
        # cut at the quietest 20 ms inside the gap (padded), never inside a word
        lo, hi = int(cut[0] * sr), int(max(cut[1], cut[0] + 0.02) * sr)
        hop = int(0.01 * sr); best = (cut[0] + cut[1]) / 2
        if hi - lo > 2 * hop:
            e = [(float(np.sum(a[j:j + 2 * hop] ** 2)), j) for j in range(lo, hi - 2 * hop, hop)]
            best = (min(e)[1] + hop) / sr
        r['cut_s'] = round(best, 3); r['gap_s'] = round(cut[1] - cut[0], 3)
        l0 = a[:int(best * sr)]
        p = f'{L0D}/{k}.wav'; sf.write(p, l0, sr)
        h0 = ' '.join(w[0] for w in words if w[2] <= best + 0.05)
        r['wer_l0'] = round(wer_of(L0, h0), 3); r['f0_l0'], _ = f0_of(p); r['dur_l0'] = round(len(l0) / sr, 2)
    r['pass'] = bool(r['f0'] and wer <= 0.2 and 165 <= r['f0'] <= 230)
    res[k] = r
    print(k, 'WER', wer, 'F0', f0, 'L0cut', r.get('cut_s'), 'PASS' if r['pass'] else '', flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)
json.dump(res, open(OUT, 'w'), indent=1)
n = len(res); p = sum(1 for r in res.values() if r['pass'])
for c in sorted({k.rsplit('_s', 1)[0] for k in res}):
    ks = [k for k in res if k.rsplit('_s', 1)[0] == c]
    f0s = sorted(res[k]['f0'] for k in ks if res[k]['f0'])
    print(f'{c}: {len(ks)} draws, WER<=0.2 {sum(res[k]["wer"] <= 0.2 for k in ks)}, pass {sum(res[k]["pass"] for k in ks)}, '
          f'F0 min {f0s[0] if f0s else "-"} med {np.median(f0s) if f0s else "-"} max {f0s[-1] if f0s else "-"}', flush=True)
print('SCREEN-DONE', n, 'draws', p, 'pass', round(time.time() - t0), 's', flush=True)
