"""Formants of the probe words (Praat Burg via parselmouth, female ceiling 5500 Hz) over the voiced part of each
isolated word: F1/F2/F3 at 20/50/80 % and the F3 minimum over the middle 60 % (r-colouring). Fronting = higher F2;
a lowered onset = higher F1. Usage: python probe_measure.py <probe dir>"""
import json, sys, statistics as st
import numpy as np, parselmouth
d = sys.argv[1]
meta = json.load(open(f'{d}/meta.json'))
rows = []
for m in meta:
    snd = parselmouth.Sound(m['wav'])
    pit = snd.to_pitch(time_step=0.005, pitch_floor=120, pitch_ceiling=400)
    ts = pit.xs(); f0 = pit.selected_array['frequency']
    v = ts[f0 > 0]
    if len(v) < 4:
        rows.append({**m, 'err': 'unvoiced'}); continue
    a, b = v[0], v[-1]
    fm = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    def F(n, frac): return fm.get_value_at_time(n, a + frac * (b - a))
    mid = [fm.get_value_at_time(3, t) for t in np.linspace(a + 0.2 * (b - a), a + 0.8 * (b - a), 25)]
    mid = [x for x in mid if x == x]
    rows.append({**m, 'vdur': round(b - a, 3),
                 **{f'F{n}_{int(fr*100)}': round(F(n, fr)) for n in (1, 2, 3) for fr in (0.2, 0.5, 0.8) if F(n, fr) == F(n, fr)},
                 'F3min': round(min(mid)) if mid else None})
json.dump(rows, open(f'{d}/formants.json', 'w'), ensure_ascii=False, indent=1)
agg = {}
for r in rows:
    if 'err' in r: continue
    agg.setdefault((r['lex'], r['sym']), []).append(r)
print('lexset sym   n  vdur  F1@20 F2@20 | F1@50 F2@50 | F2@80  F3min  dropped')
for (lex, sym), rs in agg.items():
    g = lambda k: round(st.mean([r[k] for r in rs if k in r]))
    print(f"{lex:6} {sym:5} {len(rs):2} {st.mean(r['vdur'] for r in rs):.2f}  {g('F1_20'):5} {g('F2_20'):5} | {g('F1_50'):5} {g('F2_50'):5} | {g('F2_80'):5} {g('F3min'):5}  {rs[0]['dropped']}")
