"""VoxCPM2 (Apache-2.0) re-performance from the light references. Usage:
  CFGS=raw,f103p05 TAG=probe MODES=U,C [LINES=0,1] run9.sh vox build_light/pod/render_vox_light.py
MODES gives the mode of take k (one take per entry):
  U = ultimate clone: prompt = the line's reference + its words (her cadence and accent carry over), reference_wav = same clip
  C = controllable clone: '(style note)' + line, reference_wav = the line's reference
cfg_value 2.0, inference_timesteps 10 (voice7 settings)."""
import os, sys, time, subprocess
sys.path.insert(0, '/workspace/taylor/voice9/build_light/pod')
from bl import *


def gpu_free_mib():
    o = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout
    return int(o.strip().split('\n')[0])


t0 = time.time()
while gpu_free_mib() < 30000:
    print('GPU busy, free MiB', gpu_free_mib(), 'waiting', flush=True); time.sleep(30)
    if time.time() - t0 > 3600: sys.exit('GPU-WAIT-TIMEOUT')
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's', SR, flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
MODES = os.environ.get('MODES', 'U,C,U').split(',')
TAG = os.environ.get('TAG', 'full')
for cfg in os.environ['CFGS'].split(','):
    d = f'{TK}/{cfg}/vox_{TAG}'; os.makedirs(d, exist_ok=True)
    for i in LN:
        ref, rtext = ref_of(cfg, i)
        drive = DRIVE[i]
        for k, md in enumerate(MODES):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(cfg, 'vox', i, k, 0 if md == 'U' else 1) + (500 if TAG != 'probe' else 0)
            seed_all(seed); t1 = time.time()
            if md == 'C':
                text = f"({DRIVES[drive]['vox_note']}){LINES[i]}"; mode = 'controllable clone'
                w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            else:
                text = LINES[i]; mode = 'ultimate clone'
                w = m.generate(text=text, prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'engine': 'VoxCPM2 (openbmb/VoxCPM2, voxcpm 2.0.3), Apache-2.0', 'line': i, 'take': k,
                     'drive': drive, 'mode': mode, 'mode_code': md, 'text': text, 'reference': ref,
                     'reference_text': rtext if md == 'U' else None, 'cfg_value': 2.0, 'inference_timesteps': 10,
                     'seed': seed, 'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(cfg, TAG, f'l{i}_t{k}', md, dur, 's in', round(time.time() - t1, 1), flush=True)
    print(cfg, 'CFG-DONE', round(time.time() - t0), flush=True)
print('VOX-DONE', flush=True)
