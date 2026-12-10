"""Timbre change of references with Praat "Change gender" (parselmouth). The changed clips are only REFERENCES: the
teachers re-perform from them, so no Praat-processed audio is in any output.
Per clip: new pitch median = the clip's own median * 2^(pitch_st/12) (mood differences between clips are kept),
formant shift ratio, pitch range factor, duration factor 1.0, pitch floor 75 / ceiling 600 Hz.
Usage: mkrefs_mod.py hmod,gmod,ctl | mixmod"""
import json, os, shutil, sys
import numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import R7, SRC, CANDS, DRIVE_LIST, src_clip, src_text


def median_f0(snd):
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = p.selected_array['frequency']; f = f[f > 0]
    return float(np.median(f))


def change(src, dst, lv):
    snd = parselmouth.Sound(src)
    med = median_f0(snd); new = med * 2 ** (lv['pitch_st'] / 12)
    out = call(snd, 'Change gender', 75, 600, lv['formant'], new, lv['range'], 1.0)
    w = out.values.reshape(-1); pk = float(np.abs(w).max())
    if pk > 0.95: w = w * (0.95 / pk)
    sf.write(dst, w, int(out.sampling_frequency), subtype='PCM_16')
    return round(med, 1), round(median_f0(parselmouth.Sound(dst)), 1)


for v in sys.argv[1].split(','):
    if v == 'ctl':   # unmodified source references, only for calibrating the checks (plain clones), never shipped
        for skey, name in (('H', 'ctl_H'), ('G', 'ctl_G')):
            d = f'{R7}/{name}@raw'; os.makedirs(d, exist_ok=True); meta = {'variant': name, 'dir': f'{name}@raw', 'kind': 'control (unmodified source; measurement only)', 'drives': {}}
            for drive in DRIVE_LIST:
                clip = SRC[skey]['perf'][drive]; fn = f'{skey}_{clip}.wav'
                if not os.path.exists(f'{d}/{fn}'):
                    w, sr = sf.read(src_clip(skey, clip)); sf.write(f'{d}/{fn}', w, sr, subtype='PCM_16')
                meta['drives'][drive] = {'file': fn, 'text': src_text(skey, clip), 'perf': [SRC[skey]['id'], clip]}
            json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1); print('built', name, flush=True)
        continue
    c = CANDS[v]
    bases = [(f'{R7}/{v}@{b}_raw', b) for b in c['blends']] if 'blends' in c else [(None, None)]
    for base, bk in bases:
        for lk, lv in c['levels'].items():
            sub = f'{v}@{bk}_{lk}' if bk else f'{v}@{lk}'
            d = f'{R7}/{sub}'; os.makedirs(d, exist_ok=True)
            meta = json.load(open(f'{base}/meta.json')) if base else {'variant': v, 'kind': c['kind'], 'drives': {}}
            meta.update(dir=sub, mod={'tool': 'praat-parselmouth 0.4.7, Change gender', **lv,
                                      'pitch_rule': 'new median = clip median * 2^(pitch_st/12)', 'duration_factor': 1.0,
                                      'pitch_floor': 75, 'pitch_ceiling': 600}, f0={})
            if base: shutil.copy(f'{base}/blend.pt', f'{d}/blend.pt')
            done = {}
            for drive, (skey, clip) in c['perf'].items():
                fn = f'{skey}_{clip}.wav'
                if fn not in done:
                    src = f'{base}/{fn}' if base else src_clip(skey, clip)
                    done[fn] = change(src, f'{d}/{fn}', lv); meta['f0'][fn] = {'before': done[fn][0], 'after': done[fn][1]}
                if not base: meta['drives'][drive] = {'file': fn, 'text': src_text(skey, clip), 'perf': [SRC[skey]['id'], clip]}
            json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
            print('built', sub, meta['f0'], flush=True)
print('MOD-DONE', flush=True)
