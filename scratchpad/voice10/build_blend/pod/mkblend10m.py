"""Blend references, male-register version (cbx venv; run with -I). Round-9 mkblend9.py method with one change, found by
probing (res/probe notes): a mixed her+partner S3Gen prompt flips between her register (~190 Hz) and his (~100 Hz) inside a
clip, so the S3Gen prompt here is the PARTNER'S audio only (his 12 highest-pitched read sentences, light WORLD pitch touch
+2 st, refs_blend/prompts/p_hi_w20.wav). The blend is in the speaker vectors: CAMPPlus x-vector (S3Gen) and VoiceEncoder
vector (T3) = weighted mean of her and his unit vectors (her: 65 clean clips >= 2.5 s; his: 120 sentences), re-normalised.
ChatterboxVC (MIT) converts each of her 20 reference performances (her words, cadence and inflection kept).
Usage: run10.sh cbx -I build_blend/scripts/mkblend10m.py 0.5,0.4,0.3 [prompt_name]  -> refs_blend/m50/ ... (+ blend.pt, meta.json)"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda'); SR = 24000
VV = torch.load(f'{RB}/vectors.pt'); X, V, xnorm, vnorm = VV['X'], VV['V'], VV['xnorm'], VV['vnorm']
PN = sys.argv[2] if len(sys.argv) > 2 else 'p_hi_w20'
prompt = librosa.load(f'{RB}/prompts/{PN}.wav', sr=SR)[0][:10 * SR].astype(np.float32)
pinfo = json.load(open(f'{RB}/prompts/prompts.json'))
for ws in sys.argv[1].split(','):
    wh = float(ws); cfg = f'm{int(round(wh * 100))}' + ('' if PN == 'p_hi_w20' else '_' + PN)
    d = f'{RB}/{cfg}'; os.makedirs(d, exist_ok=True)
    rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
    xb = wh * X['her'] + (1 - wh) * X['partner']; xb = xb / xb.norm() * xnorm
    vb = wh * V['her'] + (1 - wh) * V['partner']; vb = vb / vb.norm() * vnorm
    rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    vc.ref_dict = rd
    torch.save({'ve': vb, 'xvec': xb, 'w_her': wh, 'w_partner': round(1 - wh, 2)}, f'{d}/blend.pt')
    meta = {'cfg': cfg, 'w_her': wh, 'w_partner': round(1 - wh, 2), 'prompt': f'partner only: refs_blend/prompts/{PN}.wav',
            'prompt_info': {k: v for k, v in pinfo.items() if k != 'hi_sents'}, 'prompt_sents': [r['id'] for r in pinfo['hi_sents']],
            'method': 'ChatterboxVC: S3 tokens of her performance -> S3Gen with ref_dict = embed_ref(partner prompt), embedding replaced by the '
                      'weighted mean of unit CAMPPlus x-vectors (her w, partner 1-w); VE blend = weighted mean of unit VoiceEncoder vectors (used by T3 at render)',
            'refs': {}}
    for rid in REF_IDS:
        w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        sf.write(f'{d}/{rid}.wav', w, SR, subtype='PCM_16')
        meta['refs'][rid] = {'file': f'{rid}.wav', 'text': ref_text(rid), 'dur': round(len(w) / SR, 2)}
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('built', cfg, round(time.time() - t0), flush=True)
print('BLENDM-DONE', flush=True)
