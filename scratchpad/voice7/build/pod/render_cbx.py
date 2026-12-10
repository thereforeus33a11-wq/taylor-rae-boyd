"""Chatterbox 0.5B (MIT) renders. Usage: run7.sh cbx render_cbx.py v1,v2 [LINES=0,3 TAKES=3]
Per drive: conds = prepare_conditionals(variant reference for that drive). For blend variants (chosen.json
'override_emb': true) the T3 VoiceEncoder vector and the S3Gen x-vector are replaced by the interpolated blend vectors.
take 0, 1: drives[d].cbx (exaggeration, cfg_weight); take 2: drives[d].cbx_hot for lively drives, else .cbx.
temperature 0.8. Never called without our variant reference (the built-in conds are a recording of a person)."""
import os, sys, time, json, torch
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import *
from chatterbox.tts import ChatterboxTTS
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda')
print('loaded', round(time.time() - t0), 's', flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
for v in sys.argv[1].split(','):
    c = chosen()[v]; d = f'{TK}/{v}/cbx'; os.makedirs(d, exist_ok=True)
    bl = torch.load(f"{R7}/{c['dir']}/blend.pt") if c.get('override_emb') else None
    for drive in DRIVE_LIST:
        todo = [(i, k) for i in LN if DRIVE[i] == drive for k in range(NT) if not os.path.exists(f'{d}/l{i}_t{k}.wav')]
        if not todo: continue
        ref, rtext, _, _ = vref(v, drive)
        m.prepare_conditionals(ref, exaggeration=0.5)
        if bl is not None:
            g = m.conds.gen['embedding']
            m.conds.gen['embedding'] = bl['xvec'].reshape(1, -1).to(device=g.device, dtype=g.dtype)
            s = m.conds.t3.speaker_emb
            m.conds.t3.speaker_emb = bl['ve'].reshape(1, -1).to(device=s.device, dtype=s.dtype)
        for i, k in todo:
            P = DRIVES[drive]['cbx_hot'] if (k == 2 and DRIVES[drive]['lively']) else DRIVES[drive]['cbx']
            seed = seed_of(v, 'cbx', i, k); seed_all(seed); t1 = time.time()
            w = m.generate(LINES[i], exaggeration=P['exaggeration'], cfg_weight=P['cfg_weight'], temperature=0.8)
            dur, peak = save_take(f'{d}/l{i}_t{k}.wav', w.squeeze(0).cpu().numpy(), m.sr)
            log_meta(d, f'l{i}_t{k}', {'teacher': 'Chatterbox 0.5B (ResembleAI/chatterbox, chatterbox-tts 0.1.7), MIT',
                     'line': i, 'take': k, 'drive': drive, 'text': LINES[i], 'reference': ref, 'reference_text': rtext,
                     'exaggeration': P['exaggeration'], 'cfg_weight': P['cfg_weight'], 'temperature': 0.8,
                     'setting': 'cbx_hot' if (k == 2 and DRIVES[drive]['lively']) else 'cbx',
                     'blend_vectors_override': bool(bl is not None), 'seed': seed, 'sr': m.sr, 'dur': dur, 'peak_raw': peak,
                     'watermark': 'Perth (kept)'})
            print(v, 'cbx', f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('CBX-DONE', flush=True)
