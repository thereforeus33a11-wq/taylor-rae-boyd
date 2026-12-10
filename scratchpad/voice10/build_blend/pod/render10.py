"""Chatterbox 0.5B (MIT) renders of his 10 test lines. Usage: run10.sh cbx -I build_blend/scripts/render10.py VAR[,VAR...]
[env LINES=0,3 TAKES=3]
VAR = <method><weight>[suffix] -> refs_blend/b<weight><suffix> (e.g. A50), or <method><cfg> -> refs_blend/<cfg> (e.g. Am50)
  method A (voice7 blend method): T3 and S3Gen conditionals from the converted (blended) reference of the drive;
           T3 VoiceEncoder vector and S3Gen x-vector replaced by the blend vectors (blend.pt of that config).
  method H (T3 hers): T3 conditionals (prompt tokens, VoiceEncoder vector) from HER original reference of the drive;
           S3Gen (timbre) conditionals from the converted reference + blend x-vector.
  method N (no override): T3 and S3Gen conditionals from the converted (and touched) reference itself, its own
           VoiceEncoder vector and x-vector (round-9 'p' style: a light touch on the reference is not pulled back).
take 0, 1: drives[d].cbx; take 2: drives[d].cbx_hot for lively drives, else .cbx; takes 3+ (env EXAG_CAP): .cbx with the
exaggeration capped (used only for lines whose first takes left his register). temperature 0.8.
Never called without one of our references (the built-in conds are a recording of a person)."""
import os, sys, time, json, re
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import *
import torch, librosa
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda')
print('loaded', round(time.time() - t0), 's', flush=True)
LN = [int(x) for x in os.environ['LINES'].split(',')] if os.environ.get('LINES') else list(range(len(LINES)))
NT = int(os.environ.get('TAKES', TAKES))
for v in sys.argv[1].split(','):
    mm = re.fullmatch(r'(A|H|N)(\d+)(\w*)', v)
    if mm:   # A50 -> refs_blend/b50 (mixed-prompt blend)
        meth, cfg = mm.group(1), f'b{mm.group(2)}{mm.group(3)}'
    else:    # Am50 -> refs_blend/m50 (partner-prompt blend)
        meth, cfg = v[0], v[1:]
    vidx = {'A': 1, 'H': 2, 'N': 3}[meth] * 100 + sum(map(ord, cfg)) % 97
    d = f'{TK}/{v}/cbx'; os.makedirs(d, exist_ok=True)
    bl = torch.load(f'{RB}/{cfg}/blend.pt')
    for drive in DRIVE_LIST:
        todo = [(i, k) for i in LN if DRIVE[i] == drive for k in range(NT) if not os.path.exists(f'{d}/l{i}_t{k}.wav')]
        if not todo: continue
        her_ref = f'{REFS}/{PERF[drive]}.wav'
        conv_ref = f'{RB}/{cfg}/{PERF[drive]}.wav'
        if meth in ('A', 'N'):
            m.prepare_conditionals(conv_ref, exaggeration=0.5)
        else:
            m.prepare_conditionals(her_ref, exaggeration=0.5)
            w24 = librosa.load(conv_ref, sr=m.sr)[0][:m.DEC_COND_LEN]
            m.conds.gen = m.s3gen.embed_ref(w24, m.sr, device='cuda')
        if meth != 'N':
            g = m.conds.gen['embedding']
            m.conds.gen['embedding'] = bl['xvec'].reshape(1, -1).to(device=g.device, dtype=g.dtype)
        if meth == 'A':
            s = m.conds.t3.speaker_emb
            m.conds.t3.speaker_emb = bl['ve'].reshape(1, -1).to(device=s.device, dtype=s.dtype)
        for i, k in todo:
            hot = (k == 2 and DRIVES[drive]['lively'])
            P = dict(DRIVES[drive]['cbx_hot'] if hot else DRIVES[drive]['cbx'])
            if os.environ.get('EXAG_CAP') and k >= 3:   # extra takes for lines that left his register: cap the exaggeration
                P['exaggeration'] = min(P['exaggeration'], float(os.environ['EXAG_CAP']))
            seed = seed_of(vidx, i, k); seed_all(seed); t1 = time.time()
            w = m.generate(LINES[i], exaggeration=P['exaggeration'], cfg_weight=P['cfg_weight'], temperature=0.8)
            dur, peak = save_take(f'{d}/l{i}_t{k}.wav', w.squeeze(0).cpu().numpy(), m.sr)
            log_meta(d, f'l{i}_t{k}', {'engine': 'Chatterbox 0.5B (chatterbox-tts 0.1.7), MIT', 'variant': v, 'method': meth,
                     'blend_cfg': cfg, 'w_her': bl['w_her'], 'w_partner': bl['w_partner'], 'line': i, 'take': k, 'drive': drive,
                     'text': LINES[i], 'her_performance_ref': PERF[drive],
                     't3_reference': conv_ref if meth in ('A', 'N') else her_ref, 's3gen_reference': conv_ref,
                     'vector_override': {'A': 'xvec + VE (blend)', 'H': 'xvec (blend)', 'N': 'none (own vectors of the touched reference)'}[meth],
                     'exaggeration': P['exaggeration'], 'cfg_weight': P['cfg_weight'], 'temperature': 0.8,
                     'setting': 'cbx_hot' if hot else 'cbx', 'seed': seed, 'sr': m.sr, 'dur': dur, 'peak_raw': peak,
                     'watermark': 'Perth (kept)'})
            print(v, f'l{i}_t{k}', dur, 's in', round(time.time() - t1, 1), flush=True)
    print(v, 'VARIANT-DONE', round(time.time() - t0), flush=True)
print('CBX-DONE', flush=True)
