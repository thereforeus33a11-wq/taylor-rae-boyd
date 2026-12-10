"""Render takes with speech engine 2's CONTROLLABLE clone: text = '(NOTE)' + line, reference_wav = the drive's ref (bn12.ref_for).
cfg 2.0, 10 steps, 48 kHz. Usage: run12.sh vox -I build_nat/scripts/bn_render.py SUB COND[,COND] LINES TAKES
  SUB = takes | screen ; LINES '0-9' or '1,4,8'; writes build_nat/SUB/COND/l<i>_t<k>.wav + meta.json (seed, note, ref, timing)."""
import json, os, sys, time, traceback
sys.path.insert(0, '/workspace/taylor/voice12/build_nat/scripts')
from bn12 import *
import torch
SUB, CS, LS, NT = sys.argv[1], sys.argv[2].split(','), parse_lines(sys.argv[3]), int(sys.argv[4])
print('gpu free', wait_gpu(10), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0, 1), flush=True)
for c in CS:
    n, r = cond_parts(c); d = f'{BN}/{SUB}/{c}'; os.makedirs(d, exist_ok=True)
    for i in LS:
        ref, rid = ref_for(c, i)
        for k in range(NT):
            o = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(o): continue
            s = seed12(c, i, k, SUB == 'screen'); seed_all(s); t1 = time.time()
            text = f'({NOTES12[n]}){LINES[i]}'
            try:
                w = m.generate(cfg_value=2.0, inference_timesteps=10, text=text, reference_wav_path=ref)
                dur, pk = save_take(o, w, SR)
                log_meta(d, f'l{i}_t{k}', {'cond': c, 'note_key': n, 'note': NOTES12[n], 'refset': r, 'ref': ref, 'ref_id': rid, 'drive': DRIVE[i],
                                         'line': i, 'take': k, 'seed': s, 'text': text, 'cfg_value': 2.0, 'inference_timesteps': 10,
                                         'mode': 'controllable', 'sr': SR, 'dur': dur, 'peak_raw': pk, 'gen_s': round(time.time() - t1, 2)})
                print(c, i, k, dur, round(time.time() - t1, 1), flush=True)
            except Exception:
                traceback.print_exc()
print('RENDER-DONE', SUB, ','.join(CS), round(time.time() - t0), flush=True)
