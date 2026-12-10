"""VoxCPM2 (Apache-2.0) re-performance of his lines from the shifted references (vox venv, GPU). Usage:
  CFGS=p6f80,p7f77 TAG=screen NTAKES=2 LINES=0,4,8 run11.sh vox build_lowher/pod/render_vox_shift.py
Mode U (ultimate clone): prompt = the line's (shifted) reference + its words, reference_wav = the same clip, so her
cadence and inflection carry over. MODE=C NOTE="..." = controllable clone instead:
"(NOTE)" + line, reference_wav only (diagnostic). cfg_value 2.0, inference_timesteps 10 (voice7/voice9 settings).
Waits until the GPU has >= 30000 MiB free before loading (another builder shares this pod)."""
import os, sys, time, subprocess
sys.path.insert(0, '/workspace/taylor/voice11/build_lowher/pod')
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
NT = int(os.environ.get('NTAKES', '3'))
TAG = os.environ.get('TAG', 'full')
for cfg in os.environ['CFGS'].split(','):
    d = f'{TK}/{cfg}/vox_{TAG}'; os.makedirs(d, exist_ok=True)
    for i in LN:
        ref, rtext = ref_of(cfg, i)
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(cfg, i, k, TAG); seed_all(seed); t1 = time.time()
            if os.environ.get('MODE', 'U') == 'C':
                text = f"({os.environ['NOTE']}){LINES[i]}"; mode = 'controllable clone (style note + reference)'
                w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10); rtext_used = None
            else:
                text = LINES[i]; mode = 'ultimate clone (prompt continuation)'; rtext_used = rtext
                w = m.generate(text=text, prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'engine': 'VoxCPM2 (voxcpm 2.0.3), Apache-2.0', 'line': i, 'take': k, 'drive': DRIVE[i],
                     'mode': mode, 'text': text, 'reference': ref, 'reference_text': rtext_used,
                     'cfg_value': 2.0, 'inference_timesteps': 10, 'seed': seed, 'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(cfg, TAG, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(cfg, 'CFG-DONE', round(time.time() - t0), flush=True)
print('VOX-DONE', flush=True)
