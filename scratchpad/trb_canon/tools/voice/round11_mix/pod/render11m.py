"""Speech engine 2 (VoxCPM2, Apache-2.0) ultimate-clone renders of his 10 lines from the mixed references, A's exact call
(round-10 render_vox10.py mode u): generate(text=line, prompt_wav_path=ref, prompt_text=ref words, reference_wav_path=ref,
cfg_value=2.0, inference_timesteps=10). Her performance per drive comes from PERF_A (A's map) or PERF_H (husky remap).
Usage: run11.sh vox -I build_mix/scripts/render11m.py VID=cfg:perf [VID=cfg:perf ...]   [env LINES= TAKES=]
Never called without one of our references."""
import os, sys, time
sys.path.insert(0, '/workspace/taylor/voice11/build_mix/scripts')
from c11m import *
print('gpu free', wait_gpu(), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's', SR, flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
for a in sys.argv[1:]:
    v, rest = a.split('='); cfg, pk = rest.split(':'); PERF = PERFS[pk]
    vidx = 400 + sum(map(ord, v)) % 97
    d = f'{TK}/{v}/vox'; os.makedirs(d, exist_ok=True)
    for i in LN:
        drive = DRIVE[i]; ref = f'{RB}/{cfg}/{PERF[drive]}.wav'; rtext = ref_text(PERF[drive])
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            seed = seed_of(vidx, i, k); seed_all(seed); t1 = time.time()
            w = m.generate(text=LINES[i], prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'engine': 'VoxCPM2 (voxcpm 2.0.3), Apache-2.0', 'variant': v, 'refs_cfg': cfg, 'perf_map': pk, 'line': i,
                     'take': k, 'drive': drive, 'mode': 'ultimate clone', 'text': LINES[i], 'reference': ref, 'her_performance_ref': PERF[drive],
                     'reference_text': rtext, 'cfg_value': 2.0, 'inference_timesteps': 10, 'seed': seed, 'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(v, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('VOX-DONE', flush=True)
