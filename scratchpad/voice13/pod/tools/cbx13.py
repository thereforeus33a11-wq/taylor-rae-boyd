"""Speech engine 1 direct renders for C6 (cbx venv, GPU; -I). Round-10 render10.py method: prepare_conditionals on the
conditioning clip (T2-converted bank sentences D performed in that delivery, joined to about 10 s), then the T3 speaker
embedding is replaced by the voice-encoder blend her 0.60 / p227 0.40 (unit vectors, re-normalised); exaggeration and
cfg_weight per delivery (c13.CBX); temperature 0.8. Register guard: a take with F0 median > 160 Hz is retaken (up to 3
extra seeds) and the guard result is logged.
Usage: run13.sh cbx -I tools/cbx13.py JOBS.json   job: {out, say, text, cond, delivery, seed, info}"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
import numpy as np, torch
print('gpu free', wait_gpu(8), flush=True)
from chatterbox.tts import ChatterboxTTS
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda')
VV = torch.load(f'{BANK}/vectors.pt'); V, vnorm = VV['V'], VV['vnorm']
vb = 0.60 * V['her'] + 0.40 * V['p227']; vb = vb / vb.norm() * vnorm
cur = None
for jf in sys.argv[1:]:
    for j in json.load(open(jf)):
        if os.path.exists(j['out']): continue
        os.makedirs(os.path.dirname(j['out']), exist_ok=True)
        P = CBX[j['delivery']]
        if cur != (j['cond'], j['delivery']):
            m.prepare_conditionals(j['cond'], exaggeration=P['exaggeration']); cur = (j['cond'], j['delivery'])
            s = m.conds.t3.speaker_emb
            m.conds.t3.speaker_emb = vb.reshape(1, -1).to(device=s.device, dtype=s.dtype)
        tries = []
        for r in range(4):
            sd = j['seed'] + 1000 * r; seed_all(sd)
            w = m.generate(j['text'], exaggeration=P['exaggeration'], cfg_weight=P['cfg_weight'], temperature=0.8).squeeze(0).cpu().numpy()
            f0 = f0_median(w.astype(np.float64), m.sr)[0]
            tries.append({'seed': sd, 'f0': round(f0, 1)})
            if f0 <= 160: break
        dur, peak = save_wav(j['out'], w, m.sr)
        rec = {k2: v for k2, v in j.items() if k2 != 'out'}
        rec.update(engine='speech engine 1', ve_blend={'her': 0.6, 'p227': 0.4}, temperature=0.8, guard_tries=tries,
                   guard_ok=tries[-1]['f0'] <= 160, sr=m.sr, dur=dur, peak_raw=peak, **P)
        log_meta(os.path.dirname(j['out']), os.path.basename(j['out'])[:-4], rec)
        print(os.path.relpath(j['out'], V13), dur, tries, flush=True)
    print('JOBS-DONE', jf, flush=True)
print('CBX13-DONE', round(time.time() - t0), flush=True)
