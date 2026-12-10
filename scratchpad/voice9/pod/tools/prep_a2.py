"""Stage A2 (GPU): fine ECAPA windows (0.8 s, hop 0.1 s) over the whole 16 kHz source, for word-level speaker checks.
Usage: run9.sh help -I tools/prep_a2.py <work dir>"""
import sys, numpy as np, soundfile as sf, torch
W = sys.argv[1]
x, sr = sf.read(f'{W}/src16.wav', dtype='float32')
from speechbrain.inference.speaker import EncoderClassifier
enc = EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/root/tl/hf/sb_ecapa', run_opts={'device': 'cuda'})
L, H = int(0.8 * sr), int(0.1 * sr)
starts = np.arange(0, len(x) - L, H)
xt = torch.from_numpy(x); out = []
for i in range(0, len(starts), 512):
    b = torch.stack([xt[s:s + L] for s in starts[i:i + 512]]).cuda()
    with torch.no_grad():
        out.append(enc.encode_batch(b).squeeze(1).float().cpu().numpy())
E = np.concatenate(out).astype(np.float16)
np.savez(f'{W}/ecapa_fine.npz', start=starts / sr, dur=0.8, emb=E)
print('A2-DONE', E.shape, flush=True)
