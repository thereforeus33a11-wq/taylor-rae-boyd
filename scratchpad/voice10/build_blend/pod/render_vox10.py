"""VoxCPM2 (Apache-2.0) renders of his 10 lines from the blended references. Usage:
run10.sh vox -I build_blend/scripts/render_vox10.py VAR[,VAR] [env LINES= TAKES=]
VAR = V<mode><cfg>, e.g. Vum50 / Vcm50: references refs_blend/<cfg> (her performance per drive, timbre moved by ChatterboxVC).
  mode u = ultimate clone: prompt = the drive's blended reference + its words (her cadence and inflection continue),
           reference_wav = same clip
  mode c = controllable clone: '(voice + style note)' + line, reference_wav = blended reference; the note describes HIM
           (a soft, light young man's voice) and the drive's mood (lines10_him.json drive_notes_him)
  mode x = per take: take 0, 1 ultimate, take 2 controllable
cfg_value 2.0, inference_timesteps 10. Never called without one of our references."""
import os, sys, time, re
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import *
print('gpu free', wait_gpu(), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
print('loaded', round(time.time() - t0), 's', SR, flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
NOTES = L10['drive_notes_him']
VOICE = os.environ.get('VOICE_NOTE', "a soft, light young man's voice in his early twenties, gentle tenor, natural Southern accent")
for v in sys.argv[1].split(','):
    mode, cfg = v[1], v[2:]
    vidx = 400 + sum(map(ord, v)) % 97
    d = f'{TK}/{v}/vox'; os.makedirs(d, exist_ok=True)
    for i in LN:
        drive = DRIVE[i]; ref = f'{RB}/{cfg}/{PERF[drive]}.wav'; rtext = ref_text(PERF[drive])
        for k in range(NT):
            out = f'{d}/l{i}_t{k}.wav'
            if os.path.exists(out): continue
            mk = mode if mode != 'x' else ('u' if k < 2 else 'c')
            seed = seed_of(vidx, i, k); seed_all(seed); t1 = time.time()
            if mk == 'c':
                text = f"({VOICE}, {NOTES[drive]}){LINES[i]}"; how = 'controllable clone'
                w = m.generate(text=text, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            else:
                text = LINES[i]; how = 'ultimate clone'
                w = m.generate(text=text, prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            dur, peak = save_take(out, w, SR)
            log_meta(d, f'l{i}_t{k}', {'engine': 'VoxCPM2 (voxcpm 2.0.3), Apache-2.0', 'variant': v, 'blend_cfg': cfg, 'line': i, 'take': k,
                     'drive': drive, 'mode': how, 'text': text, 'reference': ref, 'her_performance_ref': PERF[drive],
                     'reference_text': rtext if mk == 'u' else None, 'cfg_value': 2.0, 'inference_timesteps': 10, 'seed': seed,
                     'sr': SR, 'dur': dur, 'peak_raw': peak})
            print(v, 'vox', f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('VOX-DONE', flush=True)
