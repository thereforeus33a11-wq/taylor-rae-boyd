"""E2b selection (acc-env: Praat via blandness.py). Per take: median F0 and BLANDNESS (as msel.py measures them).
Per variant and line: keep takes with WER <= wer_limit, median F0 inside 160-230 Hz and still b22 (WavLM-SV cosine to b22's
L0 >= the same-speaker bar AND closer to b22 than to the Kokoro donor clip); of those the lowest WER, then the highest
similarity to b22. Fallbacks (flagged): drop the identity gate (highest sim to b22 first), then the F0 gate, then WER.
Writes e2b/aud/<variant>.wav + _l<i>.wav (24 kHz, 0.45 s gaps) with lines.json beside them, and e2b/select.json.
Same-speaker bar: moodvoice.build_refs's rule on b22's own Base clones (this run's C_b22 takes + aud/A_qa_docs_std_k11_l1..6):
5th percentile - 0.02, clipped to 0.85..0.93."""
import json, os, sys, shutil
import numpy as np, parselmouth
sys.path.insert(0, '/workspace/taylor/accent')
import blandness as b
from common import ACC, LINES, write_audition
from wern import wer_limit
import soundfile as sf

E = f'{ACC}/e2b'; TK = f'{E}/takes'; LO, HI = 160.0, 230.0
res = json.load(open(f'{E}/takes.json'))
calib = res.pop('_calib')
fp = f'{E}/f0.json'
f0 = json.load(open(fp)) if os.path.exists(fp) else {}
for k in sorted(res):
    if k in f0: continue
    s = parselmouth.Sound(f'{TK}/{k}.wav').convert_to_mono()
    r = b.voice_report(k, [s])
    f0[k] = {'f0': round(r['agg']['f0_median_hz'], 1) if 'agg' in r else None,
             'bland': round(r['blandness'], 1) if 'agg' in r else None}
for k, p in (('b22_L0', f'{ACC}/mine/qwen/qa_docs_std_k11.wav'), ('kokoro_rwA', f'{E}/ref/rwA.wav')):
    if k not in f0:
        r = b.voice_report(k, [parselmouth.Sound(p).convert_to_mono()])
        f0[k] = {'f0': round(r['agg']['f0_median_hz'], 1), 'bland': round(r['blandness'], 1)}
json.dump(f0, open(fp, 'w'), indent=1)
for k, x in res.items(): x.update(f0[k])

same = [x['sim_b22'] for x in res.values() if x['variant'] == 'C_b22'] + list(calib['b22_own_clones'].values())
p5 = float(np.percentile(same, 5)); thr = float(np.clip(p5 - 0.02, 0.85, 0.93))
other = list(calib['other_auditions_l0'].values())
out = {'same_speaker_bar': round(thr, 4), 'same_p5': round(p5, 4), 'same_n': len(same),
       'same_range': [round(min(same), 4), round(float(np.median(same)), 4), round(max(same), 4)],
       'other_auditions_l0': [round(min(other), 4), round(float(np.median(other)), 4), round(max(other), 4)],
       'other_above_bar': sorted(k for k, v in calib['other_auditions_l0'].items() if v >= thr),
       'kokoro_vs_b22': calib['kokoro_rwA_lines'], 'f0_b22_L0': f0['b22_L0'], 'f0_kokoro_rwA': f0['kokoro_rwA'],
       'variants': {}}
print(f"same-speaker bar {thr:.3f} (p5 {p5:.3f} of {len(same)} b22 clones, range {out['same_range']}); "
      f"other auditions' L0 vs b22: {out['other_auditions_l0']}, above bar: {out['other_above_bar']}", flush=True)
for v in sorted({x['variant'] for x in res.values()}):
    picks, info = [], []
    for i in range(len(LINES)):
        ts = [dict(x, key=k) for k, x in res.items() if x['variant'] == v and x['line'] == i]
        band = [t for t in ts if t['wer_ok'] and t['f0'] and LO <= t['f0'] <= HI]
        ok = [t for t in band if t['sim_b22'] >= thr and t['sim_b22'] > t['sim_kokoro']]
        flag = ''
        if not ok and band:
            ok = sorted(band, key=lambda t: -t['sim_b22'])[:1]; flag = 'identity gate fails'
        if not ok:
            ok = sorted([t for t in ts if t['wer_ok'] and t['f0']], key=lambda t: min(abs(t['f0'] - LO), abs(t['f0'] - HI)))[:1]
            flag = 'F0 out of band'
        if not ok:
            ok = sorted(ts, key=lambda t: t['wer'])[:1]; flag = 'WER fails'
        best = sorted(ok, key=lambda t: (t['wer'], -t['sim_b22']))[0]
        picks.append(best['key'])
        info.append({'line': i, 'take': best['key'], 'wer': best['wer'], 'f0': best['f0'], 'bland': best['bland'],
                     'sim_b22': best['sim_b22'], 'sim_kokoro': best['sim_kokoro'], 'heard': best['heard'], 'flag': flag,
                     'takes_wer_f0_ok': len(band), 'takes_all_gates': sum(1 for t in band if t['sim_b22'] >= thr and t['sim_b22'] > t['sim_kokoro']),
                     'takes': len(ts)})
    wavs = [sf.read(f'{TK}/{k}.wav', dtype='float32')[0] for k in picks]
    d = f'{E}/aud'; write_audition(d, v, wavs, 24000)
    sims = [x['sim_b22'] for x in info]; allt = [x for x in res.values() if x['variant'] == v]
    out['variants'][v] = {'lines': info, 'sim_b22_mean': round(float(np.mean(sims)), 4), 'sim_b22_min': round(min(sims), 4),
                          'sim_kokoro_mean': round(float(np.mean([x['sim_kokoro'] for x in info])), 4),
                          'lines_same_speaker': sum(s >= thr for s in sims),
                          'lines_closer_to_b22_than_kokoro': sum(x['sim_b22'] > x['sim_kokoro'] for x in info),
                          'all_takes_closer_to_b22': f"{sum(x['sim_b22'] > x['sim_kokoro'] for x in allt)}/{len(allt)}",
                          'all_takes_all_gates': f"{sum(x['wer_ok'] and x['f0'] and LO <= x['f0'] <= HI and x['sim_b22'] >= thr and x['sim_b22'] > x['sim_kokoro'] for x in allt)}/{len(allt)}", 'flags': [x['flag'] for x in info if x['flag']],
                          'all_takes_sim_b22_median': round(float(np.median([x['sim_b22'] for x in allt])), 4),
                          'all_takes_wer_ok': f"{sum(x['wer_ok'] for x in allt)}/{len(allt)}",
                          'all_takes_f0_in_band': f"{sum(1 for x in allt if x['f0'] and LO <= x['f0'] <= HI)}/{len(allt)}",
                          'all_takes_f0_median': round(float(np.median([x['f0'] for x in allt if x['f0']])), 1)}
    o = out['variants'][v]
    print(f"{v}: sim_b22 mean {o['sim_b22_mean']} min {o['sim_b22_min']} ({o['lines_same_speaker']}/7 >= bar), "
          f"sim_kokoro {o['sim_kokoro_mean']}, closer to b22 {o['lines_closer_to_b22_than_kokoro']}/7 | all takes: all gates {o['all_takes_all_gates']}, closer to b22 {o['all_takes_closer_to_b22']}, WER ok {o['all_takes_wer_ok']}, F0 in band "
          f"{o['all_takes_f0_in_band']} (median {o['all_takes_f0_median']} Hz) | flags {o['flags']}", flush=True)
    for x in info:
        print(f"   l{x['line']} {x['take']}: wer {x['wer']} F0 {x['f0']} bland {x['bland']} sim {x['sim_b22']} "
              f"kok {x['sim_kokoro']} {x['flag']} | {x['heard'][:90]}", flush=True)
shutil.copy(f'{ACC}/lines.json', f'{E}/aud/lines.json')
json.dump(out, open(f'{E}/select.json', 'w'), indent=1, ensure_ascii=False)
print('E2B-SEL-DONE', flush=True)
