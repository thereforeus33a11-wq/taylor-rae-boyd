"""voice12 PREP: re-make ONE of the MX refs with the voice-conversion engine, round-11 mkmix11.py method unchanged
(t50 = her 0.5 / p345 0.25 / p301 0.25, prompt p345hi), into voice12/smoke/repro (cbx venv, GPU). Round 11 did not seed
this step, so the output is compared by speaker embedding and F0, not by samples (repro_ref12.py).
Usage: run12.sh cbx -I tools/repro_cbx12.py v9r_026"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice12/tools')
from c12 import *
import numpy as np, torch, librosa, soundfile as sf
rid = sys.argv[1]
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
t0 = time.time(); SR = 24000
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda')
VV = torch.load(f'{V10}/build_blend/refs_blend/vectors.pt'); X, xnorm = dict(VV['X']), VV['xnorm']
X['p345'] = X.pop('partner'); W = torch.load(f'{MX_RB}/vectors_p301.pt'); X['p301'] = W['X']
meta = json.load(open(f'{MX_RB}/t50/meta.json'))
wh, w1, w2 = meta['w_her'], meta['w_p345'], meta['w_p301']
prompt = librosa.load(meta['prompt'], sr=SR)[0][:10 * SR].astype(np.float32)
rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
xb = wh * X['her'] + w1 * X['p345'] + w2 * X['p301']; xb = xb / xb.norm() * xnorm
rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
vc.ref_dict = rd
torch.manual_seed(0)
w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
d = f'{V12}/smoke/repro'; os.makedirs(d, exist_ok=True)
sf.write(f'{d}/t50_{rid}.wav', w, SR, subtype='PCM_16')
bl = torch.load(f'{MX_RB}/t50/blend.pt')
r = {'rid': rid, 'weights': [wh, w1, w2], 'prompt': meta['prompt'], 'xvec_cos_vs_stored_blend': round(float(torch.nn.functional.cosine_similarity(xb.float().reshape(1, -1), bl['xvec'].float().reshape(1, -1)).item()), 6),
     'dur': round(len(w) / SR, 2), 'gen_s': round(time.time() - t0, 1)}
json.dump(r, open(f'{V12}/smoke/res/cbx.json', 'w'), indent=1)
print('REPRO-CBX', json.dumps(r), flush=True)
