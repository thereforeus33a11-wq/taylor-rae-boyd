"""Re-render check for round 10's A (blend_vox50f = takes Vum50f5, packed as Vum50f5lo). Same speech-engine call, same
reference clip and same seed as A's picked takes for lines 1 and 10 (l0_t1, l9_t0). Round-10 files are only read; output
goes to /workspace/taylor/voice11/a_check. Usage: run11.sh vox -I tools/rerender_a.py"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import TK, RB, LINES, DRIVE, PERF, ref_text, seed_of, seed_all, save_take   # read-only constants and helpers
import numpy as np, soundfile as sf
from voxcpm import VoxCPM
OUT = '/workspace/taylor/voice11/a_check'; os.makedirs(OUT, exist_ok=True)
V, CFG = 'Vum50f5', 'm50f5'; vidx = 400 + sum(map(ord, V)) % 97
old_meta = json.load(open(f'{TK}/{V}/vox/meta.json'))
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False); SR = m.tts_model.sample_rate
res = {'variant': V, 'refs_cfg': CFG, 'load_s': round(time.time() - t0, 1), 'takes': {}}
for i, k in ((0, 1), (9, 0)):
    key = f'l{i}_t{k}'; drive = DRIVE[i]; ref = f'{RB}/{CFG}/{PERF[drive]}.wav'; rtext = ref_text(PERF[drive])
    seed = seed_of(vidx, i, k); old = old_meta.get(key, {})
    match = {'seed': old.get('seed') == seed, 'reference': old.get('reference') == ref, 'reference_text': old.get('reference_text') == rtext,
             'text': old.get('text') == LINES[i], 'cfg_value': old.get('cfg_value') == 2.0, 'steps': old.get('inference_timesteps') == 10}
    seed_all(seed); t1 = time.time()
    w = m.generate(text=LINES[i], prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
    out = f'{OUT}/{key}.wav'; dur, peak = save_take(out, w, SR)
    a = sf.read(out)[0]; b = sf.read(f'{TK}/{V}/vox/{key}.wav')[0]
    res['takes'][key] = {'drive': drive, 'reference': ref, 'seed': seed, 'recipe_matches_round10_meta': match, 'gen_s': round(time.time() - t1, 1),
                         'dur_new': dur, 'dur_round10': round(len(b) / SR, 2), 'bit_identical': bool(len(a) == len(b) and np.array_equal(a, b)), 'out': out}
    print(key, json.dumps(res['takes'][key]), flush=True)
json.dump(res, open(f'{OUT}/rerender.json', 'w'), indent=1)
print('RERENDER-A-DONE', flush=True)
