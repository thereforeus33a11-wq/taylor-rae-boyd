"""voice12 PREP smoke (vox venv, GPU): speech engine 2.
 A) delivery style notes: his line 2 from MX6's converted reference for that line's drive (ours, not a real person):
    U     = ultimate clone (prompt continuation), no note (MX6's own call)
    C_G/P/B = controllable clone: "(NOTE)" + line, reference_wav only (the round-10/11 style-note call)
    UN_B  = ultimate clone with the B note prefixed to the target text (does the note get spoken? does it steer?)
 B) reproducibility: re-render the packed take of line 2 for MX6 (l1_t2), MX8 (l1_t0) and round-10 C (lite l1_t0)
    with the seed, reference and words read from the stored meta.json, and compare with the stored take.
Writes smoke/out/*.wav, smoke/repro/*.wav, smoke/res/vox.json. Usage: run12.sh vox -I tools/smoke_vox12.py"""
import json, os, sys, time, hashlib, traceback
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *
import numpy as np, soundfile as sf, torch
OUT = f'{V12}/smoke/out'; REP = f'{V12}/smoke/repro'; RS = f'{V12}/smoke/res'
for d in (OUT, REP, RS): os.makedirs(d, exist_ok=True)
print('gpu free', wait_gpu(), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
res = {'engine': 'speech engine 2', 'load_s': round(time.time() - t0, 1), 'sr': SR, 'notes': NOTES, 'style': {}, 'repro': {}}
I = 1
ref, rtext, rid = mx_ref('MX6', I)
res['style_ref'] = {'variant': 'MX6', 'line': I, 'drive': DRIVE[I], 'ref': ref, 'ref_id': rid}
cases = {'U': dict(text=LINES[I], prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref)}
for k, n in NOTES.items():
    cases[f'C_{k}'] = dict(text=f'({n}){LINES[I]}', reference_wav_path=ref)
cases['UN_B'] = dict(text=f"({NOTES['B']}){LINES[I]}", prompt_wav_path=ref, prompt_text=rtext, reference_wav_path=ref)
for j, (k, kw) in enumerate(cases.items()):
    try:
        seed = 120000 + j; seed_all(seed); t1 = time.time()
        w = m.generate(cfg_value=2.0, inference_timesteps=10, **kw)
        dur, pk = save_take(f'{OUT}/{k}.wav', w, SR)
        res['style'][k] = {'ok': True, 'seed': seed, 'gen_s': round(time.time() - t1, 2), 'dur': dur, 'peak_raw': pk,
                           'text': kw['text'], 'mode': 'ultimate' if 'prompt_wav_path' in kw else 'controllable'}
        print(k, dur, 's', flush=True)
    except Exception as e:
        traceback.print_exc(); res['style'][k] = {'ok': False, 'error': repr(e)[:300]}


def cmp(a, b):
    x, sa = sf.read(a, dtype='float32'); y, sb = sf.read(b, dtype='float32')
    o = {'sr': [sa, sb], 'len_s': [round(len(x) / sa, 3), round(len(y) / sb, 3)],
         'sha256_equal': hashlib.sha256(open(a, 'rb').read()).hexdigest() == hashlib.sha256(open(b, 'rb').read()).hexdigest()}
    n = min(len(x), len(y))
    if sa == sb and n > 0:
        o['corr'] = round(float(np.corrcoef(x[:n], y[:n])[0, 1]), 5)
        o['max_abs_diff'] = round(float(np.abs(x[:n] - y[:n]).max()), 5)
    return o


jobs = []
for v, take in (('MX6', 'l1_t2'), ('MX8', 'l1_t0')):
    d = f'{MX_TK}/{v}/vox'; mt = json.load(open(f'{d}/meta.json'))[take]
    jobs.append((v, take, f'{d}/{take}.wav', mt, dict(text=mt['text'], prompt_wav_path=mt['reference'], prompt_text=mt['reference_text'],
                                                    reference_wav_path=mt['reference'])))
mt = json.load(open(f'{C10_TK_LITE}/meta.json'))['l1_t0']
jobs.append(('C10lite', 'l1_t0', f'{C10_TK_LITE}/l1_t0.wav', mt, dict(text=mt['text'], prompt_wav_path=mt['reference'],
                                                                    prompt_text=mt['reference_text'], reference_wav_path=mt['reference'])))
for v, take, orig, mt, kw in jobs:
    try:
        seed_all(mt['seed']); t1 = time.time()
        w = m.generate(cfg_value=mt['cfg_value'], inference_timesteps=mt['inference_timesteps'], **kw)
        out = f'{REP}/{v}_{take}.wav'; dur, pk = save_take(out, w, SR)
        r = {'ok': True, 'stored_take': orig, 'seed_from_meta': mt['seed'], 'reference': mt['reference'], 'cfg': mt['cfg_value'],
             'steps': mt['inference_timesteps'], 'mode': mt.get('mode'), 'gen_s': round(time.time() - t1, 2), 'out': out}
        if v.startswith('MX'):
            r['seed_formula'] = seed_mx(v, 1, int(take[-1])); r['ref_formula'] = mx_ref(v, 1)[0]
        else:
            r['seed_formula'] = seed_c10(1, 0); r['ref_formula'] = c10_ref(1)[0]
        r['seed_matches_formula'] = r['seed_formula'] == mt['seed']; r['ref_matches_formula'] = r['ref_formula'] == mt['reference']
        r['vs_stored'] = cmp(out, orig)
        res['repro'][f'{v}_{take}'] = r
        print('REPRO', v, take, json.dumps(r['vs_stored']), flush=True)
    except Exception as e:
        traceback.print_exc(); res['repro'][f'{v}_{take}'] = {'ok': False, 'error': repr(e)[:300]}
res['peak_alloc_gb'] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
json.dump(res, open(f'{RS}/vox.json', 'w'), indent=1)
print('SMOKE-VOX12-DONE', round(time.time() - t0), flush=True)
