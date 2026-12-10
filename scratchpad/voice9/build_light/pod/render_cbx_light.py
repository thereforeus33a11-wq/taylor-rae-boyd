"""Chatterbox 0.5B (MIT) re-performance from the light references (second engine). Usage:
  CFGS=f107p05 TAG=probe TAKES=1 [LINES=0,1] run9.sh cbx build_light/pod/render_cbx_light.py
Per line: conds = prepare_conditionals(the line's light reference). take 0, 1: drives[d].cbx (exaggeration, cfg_weight);
take 2: drives[d].cbx_hot for lively drives, else .cbx. temperature 0.8. Never called without our reference (the built-in
conds are a recording of a person). The Perth watermark stays in."""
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
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device='cuda')
print('loaded', round(time.time() - t0), 's', flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', '3'))
TAG = os.environ.get('TAG', 'full')
for cfg in os.environ['CFGS'].split(','):
    d = f'{TK}/{cfg}/cbx_{TAG}'; os.makedirs(d, exist_ok=True)
    for i in LN:
        todo = [k for k in range(NT) if not os.path.exists(f'{d}/l{i}_t{k}.wav')]
        if not todo: continue
        ref, rtext = ref_of(cfg, i); drive = DRIVE[i]
        m.prepare_conditionals(ref, exaggeration=0.5)
        for k in todo:
            hot = (k == 2 and DRIVES[drive]['lively'])
            P = DRIVES[drive]['cbx_hot'] if hot else DRIVES[drive]['cbx']
            seed = seed_of(cfg, 'cbx', i, k, 0) + (500 if TAG != 'probe' else 0); seed_all(seed); t1 = time.time()
            w = m.generate(LINES[i], exaggeration=P['exaggeration'], cfg_weight=P['cfg_weight'], temperature=0.8)
            dur, peak = save_take(f'{d}/l{i}_t{k}.wav', w.squeeze(0).cpu().numpy(), m.sr)
            log_meta(d, f'l{i}_t{k}', {'engine': 'Chatterbox 0.5B (ResembleAI/chatterbox, chatterbox-tts), MIT', 'line': i, 'take': k,
                     'drive': drive, 'text': LINES[i], 'reference': ref, 'exaggeration': P['exaggeration'], 'cfg_weight': P['cfg_weight'],
                     'temperature': 0.8, 'setting': 'cbx_hot' if hot else 'cbx', 'seed': seed, 'sr': m.sr, 'dur': dur, 'peak_raw': peak,
                     'watermark': 'Perth (kept)'})
            print(cfg, 'cbx', TAG, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(cfg, 'CFG-DONE', round(time.time() - t0), flush=True)
print('CBX-DONE', flush=True)
