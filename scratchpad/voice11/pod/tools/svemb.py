"""Speaker embeddings for the distinctness checks (help venv): ECAPA (speechbrain, Apache-2.0) and WavLM-base-plus-SV."""
import numpy as np, torch, librosa
_m = {}


def load16(p):
    w, _ = librosa.load(p, sr=16000, mono=True)
    return w.astype(np.float32)


def ecapa(w):
    if 'e' not in _m:
        from speechbrain.inference.speaker import EncoderClassifier
        _m['e'] = EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/root/tl/hf/sb_ecapa',
                                                 run_opts={'device': 'cuda'})
    with torch.no_grad():
        e = _m['e'].encode_batch(torch.tensor(w)[None].cuda()).reshape(-1).float().cpu().numpy()
    return e / np.linalg.norm(e)


def wavlm(w):
    if 'w' not in _m:
        from transformers import AutoFeatureExtractor, WavLMForXVector
        _m['wf'] = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
        _m['w'] = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').cuda().eval()
    with torch.no_grad():
        x = _m['wf'](w, sampling_rate=16000, return_tensors='pt')
        e = _m['w'](**{k: v.cuda() for k, v in x.items()}).embeddings.reshape(-1).float().cpu().numpy()
    return e / np.linalg.norm(e)


def embed(p):
    w = load16(p)
    if len(w) < 16000: w = np.pad(w, (0, 16000 - len(w)))
    return {'ecapa': ecapa(w), 'wavlm': wavlm(w)}


def centroid(es):
    c = np.mean(np.stack(es), 0)
    return c / np.linalg.norm(c)


def cos(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def f0_median(p):
    import parselmouth
    s = parselmouth.Sound(p)
    pt = s.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = pt.selected_array['frequency']; f = f[f > 0]
    return float(np.median(f)) if len(f) else 0.0
