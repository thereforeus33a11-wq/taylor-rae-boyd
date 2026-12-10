"""Chatterbox 0.5B (MIT) renders of the 10 test lines. Usage: run9.sh cbx -I render9.py VAR[,VAR...]  [env LINES=0,3 TAKES=3]
VAR = <method><weight>[p] e.g. A65, H65, ctl
  method A (voice7 blend method): T3 and S3Gen conditionals from the converted (blended) reference of the drive;
           T3 VoiceEncoder vector and S3Gen x-vector replaced by the blend vectors.
  method H (T3 hers): T3 conditionals (prompt tokens, VoiceEncoder vector) from HER original reference of the drive, so the
           token model keeps her accent and cadence; S3Gen (timbre) conditionals from the converted reference + blend x-vector.
  ctl      plain clone control: her original reference for both (never a deliverable; shows the test catches a copy).
  suffix p: the converted references were given a light Praat touch (refs_blend/b<w>p); the x-vector and VoiceEncoder
           vector then come from the touched reference itself (no override back to the untouched blend vectors).
  suffix q: Praat-touched references (b<w>p) AND the untouched blend vectors as override (voice7 mixmod style).
  other suffix x: references refs_blend/b<w>x (another light Praat touch, see its meta.json) with the blend vectors as override.
take 0, 1: drives[d].cbx; take 2: drives[d].cbx_hot for lively drives, else .cbx. temperature 0.8.
Never called without one of our references (the built-in conds are a recording of a person)."""
import os, sys, time, json, re
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import *
import torch, librosa
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda')
print('loaded', round(time.time() - t0), 's', flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
VIDX = {'ctl': 0}
for v in sys.argv[1].split(','):
    mm = re.fullmatch(r'(A|H)(\d+)([a-z]?)', v)
    m3 = None
    sfx = mm.group(3) if mm else ''
    meth, cfg = (mm.group(1), f'b{mm.group(2)}' + ('p' if sfx == 'q' else sfx)) if mm else ('ctl', None)
    override = bool(mm) and sfx != 'p'
    vidx = VIDX.get(v, (1 if meth == 'A' else 2) * 100 + int(mm.group(2)) + (0 if not sfx else 40 + ord(sfx) - 96) if mm else 0)
    m3 = re.fullmatch(r'(A|H)_(\w+)', v)
    if m3:   # named blend config (e.g. 3-way blend refs_blend/t40): blend vectors as override
        meth, cfg, override = m3.group(1), m3.group(2), True
        vidx = (1 if meth == 'A' else 2) * 100 + 90 + sum(map(ord, cfg)) % 9
    VEW = os.environ.get('VE_W')   # optional: T3 VoiceEncoder vector from a different her/FEE060 weight (style weight)
    vout = v + (f'_v{int(round(float(VEW) * 100))}' if VEW else '')
    d = f'{TK}/{vout}/cbx'; os.makedirs(d, exist_ok=True)
    bl = torch.load(f'{RB}/{cfg}/blend.pt') if cfg else None
    if VEW and bl is not None:
        VV = torch.load(f'{RB}/vectors.pt'); w_ = float(VEW)
        vb_ = w_ * VV['V']['her'] + (1 - w_) * VV['V']['fee']; bl = dict(bl); bl['ve'] = vb_ / vb_.norm() * VV['vnorm']
    for drive in DRIVE_LIST:
        todo = [(i, k) for i in LN if DRIVE[i] == drive for k in range(NT) if not os.path.exists(f'{d}/l{i}_t{k}.wav')]
        if not todo: continue
        her_ref = f'{REFS}/{PERF[drive]}.wav'
        conv_ref = f'{RB}/{cfg}/{PERF[drive]}.wav' if cfg else her_ref
        if meth == 'A':
            m.prepare_conditionals(conv_ref, exaggeration=0.5)
        else:
            m.prepare_conditionals(her_ref, exaggeration=0.5)
            if cfg:
                w24 = librosa.load(conv_ref, sr=m.sr)[0][:m.DEC_COND_LEN]
                m.conds.gen = m.s3gen.embed_ref(w24, m.sr, device='cuda')
        if bl is not None and override:   # p: Praat-touched refs keep their own x-vector (no pull back)
            g = m.conds.gen['embedding']
            m.conds.gen['embedding'] = bl['xvec'].reshape(1, -1).to(device=g.device, dtype=g.dtype)
            if meth == 'A':
                s = m.conds.t3.speaker_emb
                m.conds.t3.speaker_emb = bl['ve'].reshape(1, -1).to(device=s.device, dtype=s.dtype)
        for i, k in todo:
            hot = (k == 2 and DRIVES[drive]['lively'])
            P = DRIVES[drive]['cbx_hot'] if hot else DRIVES[drive]['cbx']
            seed = seed_of(vidx, i, k); seed_all(seed); t1 = time.time()
            w = m.generate(LINES[i], exaggeration=P['exaggeration'], cfg_weight=P['cfg_weight'], temperature=0.8)
            dur, peak = save_take(f'{d}/l{i}_t{k}.wav', w.squeeze(0).cpu().numpy(), m.sr)
            log_meta(d, f'l{i}_t{k}', {'engine': 'Chatterbox 0.5B (chatterbox-tts 0.1.7), MIT', 'variant': vout, 've_weight_her': float(VEW) if VEW else None, 'method': meth,
                     'blend_cfg': cfg, 'vector_override': bool(bl is not None and override), 'line': i, 'take': k, 'drive': drive, 'text': LINES[i], 'her_performance_ref': PERF[drive],
                     't3_reference': conv_ref if meth == 'A' else her_ref, 's3gen_reference': conv_ref,
                     'exaggeration': P['exaggeration'], 'cfg_weight': P['cfg_weight'], 'temperature': 0.8,
                     'setting': 'cbx_hot' if hot else 'cbx', 'seed': seed, 'sr': m.sr, 'dur': dur, 'peak_raw': peak,
                     'watermark': 'Perth (kept)'})
            print(v, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(vout, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('CBX-DONE', flush=True)
