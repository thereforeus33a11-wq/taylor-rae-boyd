"""VoxCPM2 (Apache-2.0) renders. Usage: run7.sh vox render_vox.py v1,v2 [LINES= TAKES=]
take 0, 2: ultimate clone (prompt = variant reference for the drive + its words; reference_wav = the same clip)
take 1:    controllable clone ('(style note)' + line, reference_wav = variant reference for the drive)
cfg_value 2.0, inference_timesteps 10."""
import os, sys, time
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import *
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's', SR, flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
for v in sys.argv[1].split(','):
    d = f'{TK}/{v}/vox'; os.makedirs(d, exist_ok=True)
    for i in LN:
        drive = DRIVE[i]; ref, rtext, _, _ = vref(v, drive)
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(v, 'vox', i, k); seed_all(seed); t1 = time.time()
            if k == 1:
                text = f"({DRIVES[drive]['vox_note']}){LINES[i]}"; mode = 'controllable clone'
                w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            else:
                text = LINES[i]; mode = 'ultimate clone'
                w = m.generate(text=text, prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'teacher': 'VoxCPM2 (openbmb/VoxCPM2, voxcpm 2.0.3), Apache-2.0', 'line': i, 'take': k,
                     'drive': drive, 'mode': mode, 'text': text, 'reference': ref, 'reference_text': rtext if k != 1 else None,
                     'cfg_value': 2.0, 'inference_timesteps': 10, 'seed': seed, 'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(v, 'vox', f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('VOX-DONE', flush=True)
