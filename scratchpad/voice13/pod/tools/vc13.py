"""Round-13 conversions (cbx venv, GPU; -I). The round-11 mkmix11.py method: the conversion engine keeps the source's words,
cadence and inflection (its speech tokens) and re-voices them with the decoder conditioned on ONE prompt (sets the register)
whose x-vector is replaced by the weighted mean of unit CAMPPlus x-vectors of her and the partners, re-normalised to the
mean raw norm. The voice-encoder (256-d) blend is saved too (used by engine 1 in C6).
Vectors (cached in bank13/vectors.pt): her = up to 120 of her dataset segments; p345 = round-10 partner sentences;
p301 = voice11/partner2 sentences; p294, p227 = round-13 VCTK sentences (>= 2.5 s, up to 120).
Usage: run13.sh cbx -I tools/vc13.py JOBS.json [JOBS.json ...]
JOBS.json = [{"timbre": "T1", "src": path, "out": path}, ...]  (timbre keys from c13.TIMBRES; existing outs are skipped)."""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(8), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
t0 = time.time(); SR = 24000
m = ChatterboxTTS.from_pretrained(device='cuda'); vc = ChatterboxVC(m.s3gen, 'cuda')
VP = f'{BANK}/vectors.pt'


def files_for(spk):
    if spk == 'her':
        return [s['file'] for s in json.load(open(f'{BANK}/her/segments.json'))['segments']][:120]
    if spk == 'p345':
        return [s['file'] for s in json.load(open(f'{V10}/partner/manifest.json'))['sents'] if s['dur_s'] >= 2.5][:120]
    if spk == 'p301':
        return [s['file'] for s in json.load(open(f'{V11}/partner2/manifest.json'))['sents'] if s['dur_s'] >= 2.5][:120]
    return [r['file'] for r in json.load(open(f'{SRC}/{spk}/manifest.json')) if r['dur_s'] >= 2.5][:120]


if os.path.exists(VP):
    VV = torch.load(VP); X, V, xnorm, vnorm = VV['X'], VV['V'], VV['xnorm'], VV['vnorm']
else:
    X, V, xn, vn, N = {}, {}, [], [], {}
    for spk in ('her', 'p345', 'p301', 'p294', 'p227'):
        xs, vs = [], []
        fl = files_for(spk); N[spk] = len(fl)
        for p in fl:
            w24 = librosa.load(p, sr=SR)[0][:10 * SR]
            x = m.s3gen.embed_ref(w24, SR, device='cuda')['embedding'].float().reshape(-1).cpu()
            w16 = librosa.load(p, sr=16000)[0]
            v = torch.from_numpy(np.asarray(m.ve.embeds_from_wavs([w16], sample_rate=16000))).float().reshape(-1)
            if spk == 'her': xn.append(float(x.norm())); vn.append(float(v.norm()))
            xs.append(x / x.norm()); vs.append(v / v.norm())
        X[spk] = torch.stack(xs).mean(0); X[spk] /= X[spk].norm()
        V[spk] = torch.stack(vs).mean(0); V[spk] /= V[spk].norm()
        print('vectors', spk, len(fl), round(time.time() - t0), flush=True)
    xnorm, vnorm = float(np.mean(xn)), float(np.mean(vn))
    torch.save({'X': X, 'V': V, 'xnorm': xnorm, 'vnorm': vnorm, 'n': N}, VP)
cross = {f'{a}_{b}': round(float(X[a] @ X[b]), 4) for a in X for b in X if a < b}
print('cross xvec', cross, flush=True)
cur = None
for jf in sys.argv[1:]:
    for j in json.load(open(jf)):
        if os.path.exists(j['out']): continue
        if j['timbre'] != cur:
            wh, parts, pk_, _, _ = TIMBRES[j['timbre']]
            prompt = librosa.load(f'{BANK}/prompts/{pk_}.wav', sr=SR)[0][:10 * SR].astype(np.float32)
            rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
            xb = wh * X['her'] + sum(w * X[s] for s, w in parts.items()); xb = xb / xb.norm() * xnorm
            vb = wh * V['her'] + sum(w * V[s] for s, w in parts.items()); vb = vb / vb.norm() * vnorm
            rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
            vc.ref_dict = rd; cur = j['timbre']
            torch.save({'ve': vb, 'xvec': xb, 'w_her': wh, 'partners': parts, 'prompt': pk_}, f'{BANK}/blend_{cur}.pt')
        w = vc.generate(audio=j['src']).squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        os.makedirs(os.path.dirname(j['out']), exist_ok=True)
        sf.write(j['out'], w, SR, subtype='PCM_16')
        print('vc', j['timbre'], os.path.basename(j['out']), round(time.time() - t0), flush=True)
    print('JOBS-DONE', jf, flush=True)
print('VC13-DONE', round(time.time() - t0), flush=True)
