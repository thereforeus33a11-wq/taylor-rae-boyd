"""Probe (cbx venv, -I): which part of ChatterboxVC's conditioning sets the output pitch register. Converts 3 of her refs
with several prompt/x-vector combinations. Writes refs_blend/probe/<cfg>/<rid>.wav. Measurement only."""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda'); SR = 24000
VV = torch.load(f'{RB}/vectors.pt'); X, xnorm = VV['X'], VV['xnorm']
gap = np.zeros(int(0.08 * SR), dtype=np.float32)
p_audio = np.concatenate(sum([[librosa.load(p, sr=SR)[0], gap] for p in PCLIPS[:3]], []))
her_audio = librosa.load(f'{REFS}/{PROMPT_HER}.wav', sr=SR)[0][int(0.3 * SR):]
def xv(wh):
    x = wh * X['her'] + (1 - wh) * X['partner']; return x / x.norm() * xnorm
CFG = {'P_x0': (p_audio[:10 * SR], 0.0), 'P_x50': (p_audio[:10 * SR], 0.5), 'P_x30': (p_audio[:10 * SR], 0.3),
       'P_x70': (p_audio[:10 * SR], 0.7), 'HP_x0': (np.concatenate([her_audio[:5 * SR], gap, p_audio[:5 * SR]]), 0.0),
       'PH_x50': (np.concatenate([p_audio[:5 * SR], gap, her_audio[:5 * SR]]), 0.5), 'P_own': (p_audio[:10 * SR], None)}
for cfg, (pr, wh) in CFG.items():
    d = f'{RB}/probe/{cfg}'; os.makedirs(d, exist_ok=True)
    rd = m.s3gen.embed_ref(pr.astype(np.float32), SR, device='cuda')
    if wh is not None:
        rd['embedding'] = xv(wh).reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    vc.ref_dict = rd
    for rid in ['v9r_029', 'v9r_037', 'v9r_053']:
        w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        sf.write(f'{d}/{rid}.wav', w, SR, subtype='PCM_16')
    print('done', cfg, flush=True)
print('PROBE-DONE', flush=True)
