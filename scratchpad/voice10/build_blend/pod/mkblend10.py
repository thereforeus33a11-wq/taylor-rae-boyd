"""Blend references (cbx venv; run with -I). voice7 mkrefs_blend.py / round-9 mkblend9.py method, her + male partner:
  1. speaker vectors: Chatterbox VoiceEncoder (256-d, T3) and CAMPPlus x-vector (192-d, S3Gen) = mean of unit vectors over
     her clean clips (voice9/data/wavs, >= 2.5 s) and over the partner's sentences (VCTK p345, >= 2.5 s, up to 120)
  2. blended conditioning for weight w (hers): S3Gen prompt = 10 s of audio, her part w*10 s and partner part (1-w)*10 s,
     the dominant speaker last (partner last on a tie); x-vector and VE vector = weighted mean of the unit vectors,
     re-normalised to the mean norm
  3. ChatterboxVC (MIT) converts each of her 20 reference performances into the blended timbre (her performance kept).
     Perth watermark is applied by ChatterboxVC.
Usage: run10.sh cbx -I build_blend/scripts/mkblend10.py 0.5,0.4,0.3   -> refs_blend/b50/ ... (+ blend.pt, meta.json, prompt_blend.wav)"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice10/build_blend/scripts')
from c10 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda')
vc = ChatterboxVC(m.s3gen, 'cuda')
SR = 24000
print('loaded', round(time.time() - t0), flush=True)
pman = json.load(open(f'{V10}/partner/manifest.json'))
psents = [s['file'] for s in pman['sents'] if s['dur_s'] >= 2.5][:120]
SETS = {'her': [p for p in HER_WAVS if sf.info(p).duration >= 2.5], 'partner': psents}
vec_p = f'{RB}/vectors.pt'
if os.path.exists(vec_p):
    VV = torch.load(vec_p); X, V, xnorm, vnorm = VV['X'], VV['V'], VV['xnorm'], VV['vnorm']
else:
    X, V, XN, VN = {}, {}, [], []
    for s, ps in SETS.items():
        xs, vs = [], []
        for p in ps:
            w24 = librosa.load(p, sr=SR)[0][:10 * SR]
            x = m.s3gen.embed_ref(w24, SR, device='cuda')['embedding'].float().reshape(-1).cpu()
            w16 = librosa.load(p, sr=16000)[0]
            v = torch.from_numpy(np.asarray(m.ve.embeds_from_wavs([w16], sample_rate=16000))).float().reshape(-1)
            XN.append(float(x.norm())); VN.append(float(v.norm())); xs.append(x / x.norm()); vs.append(v / v.norm())
        X[s] = torch.stack(xs).mean(0); X[s] /= X[s].norm(); V[s] = torch.stack(vs).mean(0); V[s] /= V[s].norm()
        print(s, 'clips', len(xs), flush=True)
    xnorm, vnorm = float(np.mean(XN)), float(np.mean(VN))
    torch.save({'X': X, 'V': V, 'xnorm': xnorm, 'vnorm': vnorm, 'n': {k: len(v) for k, v in SETS.items()}}, vec_p)
cross = {'xvec_her_partner': round(float(X['her'] @ X['partner']), 4), 've_her_partner': round(float(V['her'] @ V['partner']), 4)}
print('cross', cross, flush=True)

gap = np.zeros(int(0.08 * SR), dtype=np.float32)
p_audio = np.concatenate(sum([[librosa.load(p, sr=SR)[0], gap] for p in PCLIPS[:3]], []))
her_audio = librosa.load(f'{REFS}/{PROMPT_HER}.wav', sr=SR)[0]


def blend(wh):
    wp = 1.0 - wh
    st = int(0.3 * SR)
    hseg = her_audio[st:st + int(wh * 10 * SR)]
    pseg = p_audio[:max(0, int(wp * 10 * SR) - len(gap))]
    order = 'partner_last' if wp >= wh else 'her_last'
    segs = [hseg, gap, pseg] if order == 'partner_last' else [pseg, gap, hseg]
    prompt = np.concatenate([s for s in segs if len(s)])[:10 * SR].astype(np.float32)
    rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
    xb = wh * X['her'] + wp * X['partner']; xb = xb / xb.norm() * xnorm
    vb = wh * V['her'] + wp * V['partner']; vb = vb / vb.norm() * vnorm
    rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    return rd, xb, vb, prompt, order


for ws in sys.argv[1].split(','):
    wh = float(ws); cfg = f'b{int(round(wh * 100))}'
    d = f'{RB}/{cfg}'; os.makedirs(d, exist_ok=True)
    rd, xb, vb, prompt, order = blend(wh)
    sf.write(f'{d}/prompt_blend.wav', prompt, SR)
    torch.save({'ve': vb, 'xvec': xb, 'w_her': wh, 'w_partner': round(1 - wh, 2)}, f'{d}/blend.pt')
    vc.ref_dict = rd
    meta = {'cfg': cfg, 'w_her': wh, 'w_partner': round(1 - wh, 2), 'cross_source': cross, 'order': order,
            'prompt': f'her {PROMPT_HER} {wh * 10:.1f} s and partner clips {(1 - wh) * 10:.1f} s, {order}',
            'partner_prompt_clips': [os.path.basename(p) for p in PCLIPS[:3]],
            'partner_vector_clips': len(psents),
            'method': 'ChatterboxVC (S3 tokens of her performance -> S3Gen with blended ref_dict); ref_dict = embed_ref(prompt) with '
                      'embedding = weighted mean of unit CAMPPlus x-vectors; VE blend = weighted mean of unit VoiceEncoder vectors',
            'refs': {}}
    for rid in REF_IDS:
        t1 = time.time()
        w = vc.generate(audio=f'{REFS}/{rid}.wav').squeeze(0).cpu().numpy()
        pk = float(np.abs(w).max()); w = w * (0.95 / pk) if pk > 0.95 else w
        sf.write(f'{d}/{rid}.wav', w, SR, subtype='PCM_16')
        meta['refs'][rid] = {'file': f'{rid}.wav', 'text': ref_text(rid), 'dur': round(len(w) / SR, 2)}
        print(cfg, rid, round(time.time() - t1, 1), 's', flush=True)
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('built', cfg, flush=True)
print('BLEND-DONE', round(time.time() - t0), flush=True)
