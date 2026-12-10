"""Measure (Praat via blandness.py) and pick seeds. Usage: msel.py <mine dir> <picks per condition> [lo hi]
Per draw: median F0, BLANDNESS (single line), duration, WER = min(WER vs standard text, WER vs the spoken text).
Per condition (variant x text kind): keep WER <= 0.2; prefer median F0 inside [lo, hi] (default 170-230 Hz), then the
livelier (lower BLANDNESS). If too few are in band, take the nearest ones; PSOLA-shift (Praat 'Change gender', formants
kept) those above the band to a 205 Hz median (below LO-10 Hz: up to 175 Hz): written as <did>_ps.wav. Writes <dir>/measure.json and <dir>/picks.json."""
import json, os, sys, math, numpy as np, parselmouth
from parselmouth.praat import call
sys.path.insert(0, '/workspace/taylor/accent')
import blandness as b
from wern import wer_of
D, NPICK = sys.argv[1], int(sys.argv[2])
LO, HI = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (170.0, 230.0)
meta = json.load(open(f'{D}/meta.json')); asr = json.load(open(f'{D}/asr.json'))
mp = f'{D}/measure.json'
ms = json.load(open(mp)) if os.path.exists(mp) else {}
for did, x in meta.items():
    if did in ms: continue
    s = parselmouth.Sound(f'{D}/{did}.wav').convert_to_mono()
    r = b.voice_report(did, [s])
    heard = asr.get(did, '')
    w = min(wer_of(x['std'], heard), wer_of(x['text'], heard))
    ms[did] = {'f0': round(r['agg']['f0_median_hz'], 1) if 'agg' in r else None,
               'bland': round(r['blandness'], 1) if 'agg' in r else None, 'dur': round(s.duration, 2),
               'wer': round(w, 3), 'heard': heard}
json.dump(ms, open(mp, 'w'), indent=1)
groups = {}
for did, x in meta.items():
    groups.setdefault((x.get('variant'), x.get('text_kind')), []).append(did)
picks = []
for (v, kind), ids in sorted(groups.items()):
    ok = [d for d in ids if ms[d]['f0'] and ms[d]['wer'] <= 0.2]
    inb = sorted([d for d in ok if LO <= ms[d]['f0'] <= HI], key=lambda d: ms[d]['bland'])
    outb = sorted([d for d in ok if d not in inb], key=lambda d: min(abs(ms[d]['f0'] - LO), abs(ms[d]['f0'] - HI)))
    sel = inb[:NPICK] + outb[:max(0, NPICK - len(inb))]
    f0s = sorted(ms[d]['f0'] for d in ids if ms[d]['f0'])
    print(f'{v:>8} {kind}: {len(ids)} draws, {len(ok)} WER-ok, {len(inb)} in {LO:.0f}-{HI:.0f} Hz; F0 '
          f'min {f0s[0]:.0f} med {np.median(f0s):.0f} max {f0s[-1]:.0f}', flush=True)
    for d in sel:
        p = dict(meta[d]); p.update(ms[d]); p['did'] = d; p['wav'] = f'{D}/{d}.wav'; p['shift_st'] = 0.0
        f0 = ms[d]['f0']
        tgt = 205.0 if f0 > HI else (175.0 if f0 < LO - 10 else None)   # lever C is for high draws; a few Hz low is fine
        if tgt:
            st = 12 * math.log2(tgt / f0)
            s = parselmouth.Sound(p['wav']).convert_to_mono()
            sh = call(s, 'Change gender', 75, 600, 1.0, tgt, 1.0, 1.0)
            sh.save(f'{D}/{d}_ps.wav', 'WAV')
            p['wav'] = f'{D}/{d}_ps.wav'; p['shift_st'] = round(st, 2)
            p['f0_after'] = round(b.voice_report(d, [sh])['agg']['f0_median_hz'], 1)
        picks.append(p)
        print(f'   pick {d}: F0 {ms[d]["f0"]} Hz, BLAND {ms[d]["bland"]}, WER {ms[d]["wer"]}, shift {p["shift_st"]} st', flush=True)
json.dump(picks, open(f'{D}/picks.json', 'w'), indent=1, ensure_ascii=False)
print('MSEL-DONE', len(picks), flush=True)
