"""VoxCPM2 voice design of her MASTER timbre from text only (no reference audio). DRAFT, not yet run.
Usage: run.sh vox design_vox.py design|retry|smoke [N]
  design: d1..d3 x N draws (default 8) of the design text  ->  design/vd_<d>_k<k>.wav + design/meta.json
  retry:  d4, d5 x N draws (only if J0 rejects every top-4 draw)
  smoke:  one d1 draw (install check)
Seeds: design = 6100 + 100*(desc_index) + k (d1 -> 6100.., d2 -> 6200.., d3 -> 6300..); retry = 6600 + 100*(0|1) + k."""
import json, os, sys, time
import numpy as np, torch
from common_alive import R, L10, seed_all, save
from voxcpm import VoxCPM

mode = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
CFG, STEPS = 2.0, 10
O = f'{R}/design'; os.makedirs(O, exist_ok=True)
TEXT = L10['design']['text']
if mode == 'retry':
    descs = [(d, t, L10['seeds']['design_retry'] + 100 * j) for j, (d, t) in enumerate(L10['design']['retry_descriptions'].items())]
else:
    descs = [(d, t, L10['seeds']['design'] + 100 * j) for j, (d, t) in enumerate(L10['design']['descriptions'].items())]
if mode == 'smoke':
    descs, N = descs[:1], 1
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's, sr', SR, flush=True)
mp = f'{O}/meta.json'
meta = json.load(open(mp)) if os.path.exists(mp) else {}
for d, desc, base in descs:
    for k in range(N):
        did = f'vd_{d}_k{k:02d}' if mode != 'smoke' else 'smoke'
        if did in meta and os.path.exists(f'{O}/{did}.wav'): continue
        seed = base + k; seed_all(seed); t1 = time.time()
        w = m.generate(text=f'({desc}){TEXT}', cfg_value=CFG, inference_timesteps=STEPS)
        dur = save(f'{O}/{did}.wav', w, SR)
        meta[did] = {'model': 'openbmb/VoxCPM2 (voxcpm 2.0.3)', 'mode': 'voice design (text description only)',
                     'desc_id': d, 'description': desc, 'text': TEXT, 'seed': seed, 'cfg': CFG, 'steps': STEPS,
                     'sr': SR, 'dur': dur, 'reference_audio': None}
        json.dump(meta, open(mp, 'w'), indent=1, ensure_ascii=False)
        print(did, dur, 's in', round(time.time() - t1, 1), 's', flush=True)
print('DESIGN-DONE', mode, round(time.time() - t0), 's', flush=True)
