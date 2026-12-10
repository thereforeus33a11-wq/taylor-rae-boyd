"""VoxCPM2 (Apache-2.0) renders from the blended references. Usage: run9.sh vox -I render_vox9.py VAR[,VAR] [LINES= TAKES=]
VAR = V<weight>[p], e.g. V45p: references refs_blend/b45p (her performance per drive, timbre moved by ChatterboxVC, optional
light Praat touch). env MODES (default u,c,u) sets each take's mode: u = ultimate clone (prompt = the drive's blended reference + its words;
reference_wav = same clip); c = controllable clone ('(style note)' + line, reference_wav = blended reference). cfg_value 2.0, inference_timesteps 10."""
import os, sys, time, re
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import *
print('gpu free', wait_gpu(), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's', SR, flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
MODES = os.environ.get('MODES', 'u,c,u').split(',')   # per take: u = ultimate clone, c = controllable clone
for v in sys.argv[1].split(','):
    mm = re.fullmatch(r'V(\d+)(p?)', v); cfg = f'b{mm.group(1)}{mm.group(2)}'
    vidx = 300 + int(mm.group(1)) + (50 if mm.group(2) else 0)
    d = f'{TK}/{v}/vox'; os.makedirs(d, exist_ok=True)
    for i in LN:
        drive = DRIVE[i]; ref = f'{RB}/{cfg}/{PERF[drive]}.wav'; rtext = ref_text(PERF[drive])
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(vidx, i, k); seed_all(seed); t1 = time.time()
            if MODES[k] == 'c':
                text = f"({DRIVES[drive]['vox_note']}){LINES[i]}"; mode = 'controllable clone'
                w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            else:
                text = LINES[i]; mode = 'ultimate clone'
                w = m.generate(text=text, prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'engine': 'VoxCPM2 (voxcpm 2.0.3), Apache-2.0', 'variant': v, 'blend_cfg': cfg, 'line': i, 'take': k,
                     'drive': drive, 'mode': mode, 'text': text, 'reference': ref, 'her_performance_ref': PERF[drive],
                     'reference_text': rtext if MODES[k] != 'c' else None, 'cfg_value': 2.0, 'inference_timesteps': 10, 'seed': seed,
                     'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(v, 'vox', f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('VOX-DONE', flush=True)
