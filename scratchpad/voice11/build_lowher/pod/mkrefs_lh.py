"""WORLD shift of her reference clips (help venv, CPU): harvest F0 (75-600 Hz), CheapTrick envelope, D4C aperiodicity,
frame period 5 ms, at the clip's own 24 kHz rate (pyworld 0.3.5, the voice7 world_mod.py rules); envelope frequency axis
scaled by 'formant' (< 1 = down), log-F0 + pitch_st (range 1.0 = her inflection kept), aperiodicity untouched unless the level has husk_db (see bl.world_apply), RMS kept.
The analysis of each ref is cached once (world_an/<rid>.npz) and every grid point is synthesised from it.
Usage: run11.sh help build_lowher/pod/mkrefs_lh.py cfg,cfg [ref ids comma list | all]"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice11/build_lowher/pod')
from bl import LEVELS, REF_IDS, REFS_IN, RL, WA, REFTXT, world_analyse, world_apply


def analyse(rid):
    p = f'{WA}/{rid}.npz'
    if os.path.exists(p): return rid
    x, fs = sf.read(f'{REFS_IN}/{rid}.wav', dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    f0, sp, ap = world_analyse(x, fs)
    np.savez(p + '.tmp.npz', x=x, fs=fs, f0=f0, sp=sp, ap=ap); os.replace(p + '.tmp.npz', p)
    return rid


def synth(job):
    cfg, rid = job; lv = LEVELS[cfg]
    z = np.load(f'{WA}/{rid}.npz'); fs = int(z['fs'])
    y, b, a = world_apply(z['x'], fs, z['f0'], z['sp'], z['ap'], lv)
    sf.write(f'{RL}/{cfg}/{rid}.wav', y.astype(np.float32), fs, subtype='PCM_16')
    return cfg, rid, round(b, 1), round(a, 1)


if __name__ == '__main__':
    cfgs = sys.argv[1].split(',')
    rids = REF_IDS if len(sys.argv) < 3 or sys.argv[2] == 'all' else sys.argv[2].split(',')
    with Pool(min(16, len(rids))) as pl: pl.map(analyse, rids)
    print('analysed', len(rids), flush=True)
    for c in cfgs: os.makedirs(f'{RL}/{c}', exist_ok=True)
    jobs = [(c, r) for c in cfgs for r in rids]
    with Pool(16) as pl: out = pl.map(synth, jobs)
    for c in cfgs:
        lv = LEVELS[c]; mp = f'{RL}/{c}/meta.json'
        meta = json.load(open(mp)) if os.path.exists(mp) else {
            'cfg': c, 'mod': {'tool': 'pyworld 0.3.5 (WORLD: harvest, CheapTrick, D4C, synthesize), frame period 5 ms, 24 kHz', **lv,
                              'formant_rule': 'spectral envelope frequency axis scaled by formant (< 1 moves formants down)',
                              'pitch_rule': 'log-F0: median + range*(lf0 - median) + pitch_st',
                              'ap_rule': 'aperiodicity unchanged' if not lv.get('husk_db') else 'aperiodicity raised by husk_db dB below 2 kHz, raised-cosine taper to 0 dB at 4.5 kHz, capped at -1 dB (never lowered)',
                              'level_rule': 'output RMS matched to the input clip'}, 'refs': {}}
        for cc, r, b, a in out:
            if cc == c: meta['refs'][r] = {'file': f'{r}.wav', 'text': REFTXT[r]['text'], 'mood': REFTXT[r]['mood'], 'f0_before': b, 'f0_after': a}
        json.dump(meta, open(mp, 'w'), indent=1)
    print('REFS-DONE', len(jobs), flush=True)
