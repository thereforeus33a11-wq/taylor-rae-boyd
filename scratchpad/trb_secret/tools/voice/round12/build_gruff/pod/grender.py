"""Speech engine 2 CONTROLLABLE-clone renders with a delivery note (vox venv, GPU).
Call: generate(text='(' + NOTE + ')' + line, reference_wav_path=our mixed ref, cfg_value=2.0, inference_timesteps=10).
Usage: run12.sh vox -I build_gruff/scripts/grender.py REFSET:NOTEKEY [...]   env ROOT (screen|full), LINES=1,4,8, TAKES
Writes build_gruff/<ROOT>/<REFSET>_<NOTEKEY>/l<i>_t<k>.wav (48 kHz) + meta.json."""
import os, sys, time
sys.path.insert(0, '/workspace/taylor/voice12/build_gruff/scripts')
from g12 import *
print('gpu free', wait_gpu(8), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's', SR, flush=True)
ROOT = os.environ.get('ROOT', 'screen')
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', '3'))
for a in sys.argv[1:]:
    rs, nk = a.split(':'); vid = f'{rs}_{nk}'
    d = f'{G}/{ROOT}/{vid}'; os.makedirs(d, exist_ok=True)
    for i in LN:
        ref, rid = gref(rs, i)
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = gseed(vid, i, k); seed_all(seed); t1 = time.time()
            text = f'({NOTE[nk]}){LINES[i]}'
            w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'engine': 'speech engine 2', 'mode': 'controllable clone', 'refset': rs, 'note_key': nk,
                     'note': NOTE[nk], 'line': i, 'take': k, 'drive': DRIVE[i], 'text': text, 'reference': ref, 'ref_id': rid,
                     'cfg_value': 2.0, 'inference_timesteps': 10, 'seed': seed, 'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(vid, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(vid, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('GRENDER-DONE', round(time.time() - t0), flush=True)
