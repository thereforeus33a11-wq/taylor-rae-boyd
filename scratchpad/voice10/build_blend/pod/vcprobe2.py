"""Probe 2 (cbx venv, -I): partner-only S3Gen prompts (no her audio: mixed prompts flip between his and her register),
x-vector blend weights. Usage: vcprobe2.py CFG=prompt_name:w_her[:all] ...  -> refs_blend/probe2/<CFG>/<rid>.wav"""
import os, sys
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda'); SR = 24000
VV = torch.load(f'{RB}/vectors.pt'); X, xnorm = VV['X'], VV['xnorm']
for a in sys.argv[1:]:
    cfg, spec = a.split('=', 1); t = spec.split(':'); pname, wh = t[0], float(t[1]); allr = len(t) > 2
    pr = librosa.load(f'{RB}/prompts/{pname}.wav', sr=SR)[0][:10 * SR].astype(np.float32)
    rd = m.s3gen.embed_ref(pr, SR, device='cuda')
    x = wh * X['her'] + (1 - wh) * X['partner']; x = x / x.norm() * xnorm
    rd['embedding'] = x.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    vc.ref_dict = rd
    d = f'{RB}/probe2/{cfg}'; os.makedirs(d, exist_ok=True)
    for rid in (REF_IDS if allr else ['v9r_029', 'v9r_037', 'v9r_053']):
        w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        sf.write(f'{d}/{rid}.wav', w, SR, subtype='PCM_16')
    print('done', cfg, flush=True)
print('PROBE2-DONE', flush=True)
