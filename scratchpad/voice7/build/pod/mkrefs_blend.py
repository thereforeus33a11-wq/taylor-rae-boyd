"""Blend references (cbx venv). For each blend candidate:
  1. per-source speaker vectors from that source's refs: Chatterbox VoiceEncoder (256-d, T3) and CAMPPlus x-vector (192-d, S3Gen)
  2. blended conditioning: S3Gen prompt = the sources' ref audio joined in proportion to the weights (10 s, dominant last),
     x-vector and VE vector = weighted mean of the unit vectors (re-normalised)
  3. ChatterboxVC (MIT): each performance clip is converted into the blended timbre (performance kept, timbre replaced).
     Perth watermark is applied by ChatterboxVC.
Writes refs7/<variant>@<blend>[_raw]/ <skey>_<clip>.wav + meta.json + blend.pt"""
import json, os, sys, numpy as np, torch, librosa, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import IN, R7, SRC, CANDS, src_clip, src_text
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
m = ChatterboxTTS.from_pretrained(device='cuda')
vc = ChatterboxVC(m.s3gen, 'cuda')
SR = 24000


def clips_of(skey):
    d = f"{IN}/refs/{SRC[skey]['dir']}"
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith('.flac') and 'enhanced' not in f and sf.info(f'{d}/{f}').duration >= 2.5: out.append(f'{d}/{f}')
    return out


X, V, XN, VN = {}, {}, [], []
for s in ('H', 'G', 'Y', 'C'):
    xs, vs = [], []
    for p in clips_of(s):
        w24 = librosa.load(p, sr=SR)[0][:10 * SR]
        x = m.s3gen.embed_ref(w24, SR, device='cuda')['embedding'].float().reshape(-1).cpu()
        w16 = librosa.load(p, sr=16000)[0]
        v = torch.from_numpy(np.asarray(m.ve.embeds_from_wavs([w16], sample_rate=16000))).float().reshape(-1)
        XN.append(float(x.norm())); VN.append(float(v.norm())); xs.append(x / x.norm()); vs.append(v / v.norm())
    X[s] = torch.stack(xs).mean(0); X[s] /= X[s].norm(); V[s] = torch.stack(vs).mean(0); V[s] /= V[s].norm()
    print(s, 'clips', len(xs), flush=True)
xnorm, vnorm = float(np.mean(XN)), float(np.mean(VN))
print('cross-source x-vector cos:', {f'{a}{b}': round(float(X[a] @ X[b]), 3) for a in X for b in X if a < b}, flush=True)


def blend(weights):
    order = sorted(weights, key=lambda s: weights[s])
    gap = np.zeros(int(0.08 * SR), dtype=np.float32); segs = []
    for s in order:
        w24 = librosa.load(src_clip(s, SRC[s]['ref']), sr=SR)[0]
        n = int(weights[s] * 10 * SR) - len(gap); st = int(0.3 * SR)
        segs += [w24[st:st + n], gap]
    prompt = np.concatenate(segs)[:10 * SR].astype(np.float32)
    rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
    xb = sum(weights[s] * X[s] for s in weights); xb = xb / xb.norm() * xnorm
    vb = sum(weights[s] * V[s] for s in weights); vb = vb / vb.norm() * vnorm
    rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    return rd, xb, vb, prompt, order


want = sys.argv[1].split(',') if len(sys.argv) > 1 else [v for v in CANDS if 'blends' in CANDS[v]]
for v in want:
    c = CANDS[v]
    for bk, weights in c['blends'].items():
        sub = f"{v}@{bk}" + ('_raw' if 'levels' in c else '')
        d = f'{R7}/{sub}'; os.makedirs(d, exist_ok=True)
        rd, xb, vb, prompt, order = blend(weights)
        sf.write(f'{d}/prompt_blend.wav', prompt, SR)
        torch.save({'ve': vb, 'xvec': xb, 'weights': weights, 'prompt_order': order}, f'{d}/blend.pt')
        vc.ref_dict = rd
        meta = {'variant': v, 'dir': sub, 'kind': c['kind'], 'blend': weights, 'prompt_order_dominant_last': order,
                'method': 'ChatterboxVC (s3gen tokens of the performance clip -> S3Gen with blended ref_dict); '
                          'ref_dict = embed_ref(sources joined by weight, 10 s) with embedding = weighted mean of unit CAMPPlus x-vectors',
                've_blend': 'weighted mean of unit VoiceEncoder vectors (for Chatterbox TTS conds)', 'drives': {}}
        done = {}
        for drive, (skey, clip) in c['perf'].items():
            name = f'{skey}_{clip}.wav'
            if name not in done:
                w = vc.generate(audio=src_clip(skey, clip)).squeeze(0).cpu().numpy()
                pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
                sf.write(f'{d}/{name}', w, SR, subtype='PCM_16'); done[name] = 1
            meta['drives'][drive] = {'file': name, 'text': src_text(skey, clip), 'perf': [SRC[skey]['id'], clip]}
        json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
        print('built', sub, list(done), flush=True)
print('BLEND-DONE', flush=True)
