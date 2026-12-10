"""Blend her 20 reference performances toward a mix of her and one or two licensed partners (cbx venv; run with -I).
Round 10 mkblend10m.py method (A = m50 there): ChatterboxVC (MIT) keeps her words, cadence and inflection (S3 tokens of
her ref); S3Gen is conditioned on ONE partner prompt (10 s of a partner's own read speech) with the x-vector replaced by the
weighted mean of the unit CAMPPlus x-vectors (her, p345, p301), re-normalised to the round-10 mean norm. The T3 VoiceEncoder
blend is saved too (unused by the speech-engine-2 render).
Vectors: her + p345 from round 10 (refs_blend/vectors.pt, read only); p301 computed here the same way (up to 120 of her
sentences >= 2.5 s) and cached in refs/vectors_p301.pt.
Spec: name:w_her:w_p345:w_p301:prompt   prompt = p345hi (round-10 p_hi_w20.wav) | any refs/prompts/<name>.wav
Usage: run11.sh cbx -I build_mix/scripts/mkmix11.py m60:0.6:0.4:0:p345hi [more specs]"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice11/build_mix/scripts')
from c11m import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda'); SR = 24000
VV = torch.load(f'{V10RB}/vectors.pt'); X, V, xnorm, vnorm = dict(VV['X']), dict(VV['V']), VV['xnorm'], VV['vnorm']
X['p345'], V['p345'] = X.pop('partner'), V.pop('partner')
vp = f'{RB}/vectors_p301.pt'
if os.path.exists(vp):
    W = torch.load(vp); X['p301'], V['p301'] = W['X'], W['V']
else:
    ps = [s['file'] for s in P2MAN['sents'] if s['dur_s'] >= 2.5][:120]
    xs, vs = [], []
    for p in ps:
        w24 = librosa.load(p, sr=SR)[0][:10 * SR]
        x = m.s3gen.embed_ref(w24, SR, device='cuda')['embedding'].float().reshape(-1).cpu()
        w16 = librosa.load(p, sr=16000)[0]
        v = torch.from_numpy(np.asarray(m.ve.embeds_from_wavs([w16], sample_rate=16000))).float().reshape(-1)
        xs.append(x / x.norm()); vs.append(v / v.norm())
    X['p301'] = torch.stack(xs).mean(0); X['p301'] /= X['p301'].norm()
    V['p301'] = torch.stack(vs).mean(0); V['p301'] /= V['p301'].norm()
    torch.save({'X': X['p301'], 'V': V['p301'], 'n': len(ps)}, vp)
    print('p301 vectors from', len(ps), 'sentences', flush=True)
cross = {f'{a}_{b}': round(float(X[a] @ X[b]), 4) for a, b in (('her', 'p345'), ('her', 'p301'), ('p345', 'p301'))}
print('cross xvec', cross, flush=True)
for spec in sys.argv[1:]:
    name, wh, w1, w2, PN = spec.split(':'); wh, w1, w2 = float(wh), float(w1), float(w2)
    assert abs(wh + w1 + w2 - 1) < 1e-6
    pf = f'{V10RB}/prompts/p_hi_w20.wav' if PN == 'p345hi' else f'{RB}/prompts/{PN}.wav'
    prompt = librosa.load(pf, sr=SR)[0][:10 * SR].astype(np.float32)
    d = f'{RB}/{name}'; os.makedirs(d, exist_ok=True)
    rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
    xb = wh * X['her'] + w1 * X['p345'] + w2 * X['p301']; xb = xb / xb.norm() * xnorm
    vb = wh * V['her'] + w1 * V['p345'] + w2 * V['p301']; vb = vb / vb.norm() * vnorm
    rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    vc.ref_dict = rd
    torch.save({'ve': vb, 'xvec': xb, 'w_her': wh, 'w_p345': w1, 'w_p301': w2}, f'{d}/blend.pt')
    meta = {'cfg': name, 'w_her': wh, 'w_p345': w1, 'w_p301': w2, 'prompt': pf, 'cross_xvec': cross,
            'method': 'ChatterboxVC: S3 tokens of her performance -> S3Gen with ref_dict = embed_ref(partner prompt), embedding replaced by '
                      'the weighted mean of unit CAMPPlus x-vectors (her, p345, p301), re-normalised', 'refs': {}}
    for rid in REF_IDS:
        w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        sf.write(f'{d}/{rid}.wav', w, SR, subtype='PCM_16')
        meta['refs'][rid] = {'file': f'{rid}.wav', 'text': ref_text(rid), 'dur': round(len(w) / SR, 2)}
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('built', name, round(time.time() - t0), flush=True)
print('MIX-DONE', flush=True)
