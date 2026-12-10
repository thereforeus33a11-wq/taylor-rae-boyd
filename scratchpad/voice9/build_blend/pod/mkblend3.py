"""Three-way blend references (cbx venv; run with -I): her + FEE060 + a synthetic designed voice (des/<cand>, VoxCPM2
voice design from text, no real person). Same method as mkblend9.py: unit-vector means per source (CAMPPlus x-vector and
VoiceEncoder), weighted and re-normalised; S3Gen prompt = the sources' audio joined by weight (10 s, dominant last);
ChatterboxVC converts her 20 reference performances into the blended timbre.
Usage: run9.sh cbx -I mkblend3.py <cand> NAME:her,fee,des [NAME:her,fee,des ...]   e.g. e1_9101 t40:0.40,0.30,0.30"""
import json, os, sys, time, glob
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda'); SR = 24000
cand = sys.argv[1]; DES = f'{B}/des/{cand}'
VE = torch.load(f'{RB}/vectors.pt')
X, V, xnorm, vnorm = dict(VE['X']), dict(VE['V']), VE['xnorm'], VE['vnorm']
xs, vs = [], []
for p in sorted(glob.glob(f'{DES}/d_*.wav')):
    w24 = librosa.load(p, sr=SR)[0][:10 * SR]
    x = m.s3gen.embed_ref(w24, SR, device='cuda')['embedding'].float().reshape(-1).cpu()
    v = torch.from_numpy(np.asarray(m.ve.embeds_from_wavs([librosa.load(p, sr=16000)[0]], sample_rate=16000))).float().reshape(-1)
    xs.append(x / x.norm()); vs.append(v / v.norm())
X['des'] = torch.stack(xs).mean(0); X['des'] /= X['des'].norm(); V['des'] = torch.stack(vs).mean(0); V['des'] /= V['des'].norm()
cross = {f'xvec_{a}_{b}': round(float(X[a] @ X[b]), 4) for a, b in (('her', 'fee'), ('her', 'des'), ('fee', 'des'))}
print('cross', cross, flush=True)
fee_meta = json.load(open(f'{B}/fee060/meta.json'))
fee_best = sorted([c for c in fee_meta['clips'] if 'file' in c and c['dur'] >= 2.5], key=lambda c: -c['snr_db'])[:8]
gap = np.zeros(int(0.08 * SR), dtype=np.float32)
AUD = {'fee': np.concatenate(sum([[librosa.load(f"{FEE}/{c['file']}", sr=SR)[0], gap] for c in fee_best], [])),
       'des': np.concatenate(sum([[librosa.load(p, sr=SR)[0], gap] for p in sorted(glob.glob(f'{DES}/d_*.wav'))[:4]], [])),
       'her': librosa.load(f'{REFS}/{PROMPT_HER}.wav', sr=SR)[0][int(0.3 * SR):]}
for spec in sys.argv[2:]:
    name, ws = spec.split(':'); wv = [float(x) for x in ws.split(',')]
    W = {'her': wv[0], 'fee': wv[1], 'des': wv[2]}
    order = sorted(W, key=lambda s: W[s])
    segs = []
    for s in order:
        if W[s] <= 0: continue
        n = int(W[s] * 10 * SR) - len(gap); segs += [AUD[s][:n], gap]
    prompt = np.concatenate(segs)[:10 * SR].astype(np.float32)
    rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
    xb = sum(W[s] * X[s] for s in W); xb = xb / xb.norm() * xnorm
    vb = sum(W[s] * V[s] for s in W); vb = vb / vb.norm() * vnorm
    rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    cfg = f'{name}'; d = f'{RB}/{cfg}'; os.makedirs(d, exist_ok=True)
    sf.write(f'{d}/prompt_blend.wav', prompt, SR)
    torch.save({'ve': vb, 'xvec': xb, 'weights': W, 'designed_voice': cand}, f'{d}/blend.pt')
    vc.ref_dict = rd
    meta = {'cfg': cfg, 'weights': W, 'designed_voice': cand, 'cross_source': cross, 'prompt_order_dominant_last': order,
            'fee_prompt_clips': [c['file'] for c in fee_best], 'her_prompt_clip': PROMPT_HER,
            'method': 'ChatterboxVC with a 3-source blended ref_dict (her, FEE060, synthetic designed voice)', 'refs': {}}
    for rid in REF_IDS:
        w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        sf.write(f'{d}/{rid}.wav', w, SR, subtype='PCM_16')
        meta['refs'][rid] = {'file': f'{rid}.wav', 'text': ref_text(rid), 'dur': round(len(w) / SR, 2)}
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('built', cfg, W, flush=True)
print('BLEND3-DONE', flush=True)
