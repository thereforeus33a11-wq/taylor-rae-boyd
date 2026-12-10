"""Chatterbox 0.5B (MIT) re-performance from the shifted references (second engine). Usage:
  CFGS=p7f86,p8f83 TAG=screen NTAKES=2 LINES=0,4,8 run10.sh cbx build_shift/pod/render_cbx_shift.py
Per line: conds = prepare_conditionals(the line's shifted reference, exaggeration 0.5); lively drives (sunny, bright, flare)
exaggeration 0.65 / cfg_weight 0.4, the others 0.45 / 0.5; temperature 0.8. Never called without our reference.
The Perth watermark stays in."""
import os, sys, time, subprocess
sys.path.insert(0, '/workspace/taylor/voice10/build_shift/pod')
from bs import *
t0 = time.time()
while int(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[0]) < 30000:
    print('GPU busy, waiting', flush=True); time.sleep(30)
    if time.time() - t0 > 3600: sys.exit('GPU-WAIT-TIMEOUT')
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device='cuda')
print('loaded', round(time.time() - t0), 's', flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('NTAKES', '3')); TAG = os.environ.get('TAG', 'full')
for cfg in os.environ['CFGS'].split(','):
    d = f'{TK}/{cfg}/cbx_{TAG}'; os.makedirs(d, exist_ok=True)
    for i in LN:
        todo = [k for k in range(NT) if not os.path.exists(f'{d}/l{i}_t{k}.wav')]
        if not todo: continue
        ref, rtext = ref_of(cfg, i); m.prepare_conditionals(ref, exaggeration=0.5)
        ex, cw = (0.65, 0.4) if DRIVE[i] in ('sunny', 'bright', 'flare') else (0.45, 0.5)
        for k in todo:
            seed = seed_of(cfg, i, k, TAG) + 50000; seed_all(seed); t1 = time.time()
            w = m.generate(LINES[i], exaggeration=ex, cfg_weight=cw, temperature=0.8)
            dur, peak = save_take(f'{d}/l{i}_t{k}.wav', w.squeeze(0).cpu().numpy(), m.sr)
            log_meta(d, f'l{i}_t{k}', {'engine': 'Chatterbox 0.5B (chatterbox-tts 0.1.7), MIT', 'line': i, 'take': k, 'drive': DRIVE[i],
                     'text': LINES[i], 'reference': ref, 'exaggeration': ex, 'cfg_weight': cw, 'temperature': 0.8, 'seed': seed,
                     'sr': m.sr, 'dur': dur, 'peak_raw': peak, 'watermark': 'Perth (kept)'})
            print(cfg, 'cbx', TAG, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(cfg, 'CFG-DONE', round(time.time() - t0), flush=True)
print('CBX-DONE', flush=True)
