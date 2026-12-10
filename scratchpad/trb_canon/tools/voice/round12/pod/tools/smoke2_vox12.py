"""voice12 restart smoke (vox venv, GPU): ONE controllable-clone render with the B style note, his line 2, from MX6's
converted reference for that line's drive (same call as PREP's C_B, seed 120003). Proves speech engine 2 loads and renders
after the /root/tl reinstall. Writes smoke2/out/C_B.wav and smoke2/res/vox.json. Usage: run12.sh vox -I tools/smoke2_vox12.py"""
import json, os, sys, time, hashlib
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *
import torch
OUT = f'{V12}/smoke2/out'; RS = f'{V12}/smoke2/res'
for d in (OUT, RS): os.makedirs(d, exist_ok=True)
print('gpu free', wait_gpu(), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
I = 1; ref, rtext, rid = mx_ref('MX6', I)
text = f"({NOTES['B']}){LINES[I]}"
seed = 120003; seed_all(seed); t1 = time.time()
w = m.generate(cfg_value=2.0, inference_timesteps=10, text=text, reference_wav_path=ref)
o = f'{OUT}/C_B.wav'; dur, pk = save_take(o, w, SR)
res = {'engine': 'speech engine 2', 'mode': 'controllable', 'note': NOTES['B'], 'line': I, 'text': text, 'ref': ref, 'ref_id': rid,
       'seed': seed, 'sr': SR, 'load_s': round(t1 - t0, 1), 'gen_s': round(time.time() - t1, 2), 'dur': dur, 'peak_raw': pk, 'out': o,
       'peak_alloc_gb': round(torch.cuda.max_memory_allocated() / 1e9, 2)}
prev = f'{V12}/smoke/out/C_B.wav'
if os.path.exists(prev):
    import numpy as np, soundfile as sf
    a, _ = sf.read(o, dtype='float32'); b, _ = sf.read(prev, dtype='float32'); n = min(len(a), len(b))
    res['vs_prep_C_B'] = {'sha256_equal': hashlib.sha256(open(o, 'rb').read()).hexdigest() == hashlib.sha256(open(prev, 'rb').read()).hexdigest(),
                          'len': [len(a), len(b)], 'corr': round(float(np.corrcoef(a[:n], b[:n])[0, 1]), 5) if n else None}
json.dump(res, open(f'{RS}/vox.json', 'w'), indent=1)
print('VOX', json.dumps(res), flush=True)
print('SMOKE2-VOX12-DONE', round(time.time() - t0), flush=True)
