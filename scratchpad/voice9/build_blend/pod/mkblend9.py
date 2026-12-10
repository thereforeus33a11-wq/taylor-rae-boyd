"""Blend references (cbx venv; run with -I). voice7 mkrefs_blend.py method, two speakers:
  1. speaker vectors: Chatterbox VoiceEncoder (256-d, T3) and CAMPPlus x-vector (192-d, S3Gen) = mean of unit vectors over
     her clean clips (voice9/data/wavs, >= 2.5 s) and over FEE060's clips (>= 2.5 s)
  2. blended conditioning for weight w (hers): S3Gen prompt = FEE060 audio (1-w)*10 s then her audio w*10 s (dominant last),
     x-vector and VE vector = weighted mean of the unit vectors, re-normalised to the mean norm
  3. ChatterboxVC (MIT) converts each of her 20 reference performances into the blended timbre (performance kept).
     Perth watermark is applied by ChatterboxVC.
Usage: run9.sh cbx -I mkblend9.py 0.75,0.65,0.55   -> refs_blend/b75/ ... (+ blend.pt, meta.json, prompt_blend.wav)"""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import *
import numpy as np, torch, librosa, soundfile as sf
print('gpu free', wait_gpu(), flush=True)
from chatterbox.tts import ChatterboxTTS
from chatterbox.vc import ChatterboxVC
t0 = time.time()
m = ChatterboxTTS.from_pretrained(device='cuda')
vc = ChatterboxVC(m.s3gen, 'cuda')
SR = 24000
print('loaded', round(time.time() - t0), flush=True)
fee_meta = json.load(open(f'{B}/fee060/meta.json'))
fee_clips = [c for c in fee_meta['clips'] if 'file' in c and c['dur'] >= 2.5]
SETS = {'her': [p for p in HER_WAVS if sf.info(p).duration >= 2.5], 'fee': [f"{FEE}/{c['file']}" for c in fee_clips]}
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
cross = {'xvec_her_fee': round(float(X['her'] @ X['fee']), 4), 've_her_fee': round(float(V['her'] @ V['fee']), 4)}
print('cross', cross, flush=True)
torch.save({'X': X, 'V': V, 'xnorm': xnorm, 'vnorm': vnorm}, f'{RB}/vectors.pt')

# FEE060 prompt audio: her cleanest clips (highest SNR), 24 kHz, joined with 80 ms gaps
fee_best = sorted(fee_clips, key=lambda c: -c['snr_db'])[:8]
gap = np.zeros(int(0.08 * SR), dtype=np.float32)
fee_audio = np.concatenate(sum([[librosa.load(f"{FEE}/{c['file']}", sr=SR)[0], gap] for c in fee_best], []))
her_audio = librosa.load(f'{REFS}/{PROMPT_HER}.wav', sr=SR)[0]


def blend(wh):
    wf = 1.0 - wh
    segs = []
    if wf > 0:
        n = int(wf * 10 * SR) - len(gap); segs += [fee_audio[:n], gap]
    n = int(wh * 10 * SR); st = int(0.3 * SR); segs += [her_audio[st:st + n]]
    prompt = np.concatenate(segs)[:10 * SR].astype(np.float32)
    rd = m.s3gen.embed_ref(prompt, SR, device='cuda')
    xb = wh * X['her'] + wf * X['fee']; xb = xb / xb.norm() * xnorm
    vb = wh * V['her'] + wf * V['fee']; vb = vb / vb.norm() * vnorm
    rd['embedding'] = xb.reshape(1, -1).to(device=rd['embedding'].device, dtype=rd['embedding'].dtype)
    return rd, xb, vb, prompt


for ws in sys.argv[1].split(','):
    wh = float(ws); cfg = f'b{int(round(wh * 100))}'
    d = f'{RB}/{cfg}'; os.makedirs(d, exist_ok=True)
    rd, xb, vb, prompt = blend(wh)
    sf.write(f'{d}/prompt_blend.wav', prompt, SR)
    torch.save({'ve': vb, 'xvec': xb, 'w_her': wh, 'w_fee060': round(1 - wh, 2)}, f'{d}/blend.pt')
    vc.ref_dict = rd
    meta = {'cfg': cfg, 'w_her': wh, 'w_fee060': round(1 - wh, 2), 'cross_source': cross,
            'prompt': f'FEE060 top-SNR clips {(1 - wh) * 10:.1f} s then her {PROMPT_HER} {wh * 10:.1f} s (dominant last)',
            'fee_prompt_clips': [c['file'] for c in fee_best],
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
