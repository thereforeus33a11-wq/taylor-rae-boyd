"""WavLM-SV (microsoft/wavlm-base-plus-sv) cosine, the same recipe as E2b's e2b_gen.py embed(): 16 kHz mono, one clip
at a time, first 20 s, L2-normalised x-vector. Also Whisper (faster-whisper small, CPU int8) for a listen-check proxy.
Usage as a module: emb(path) -> np.ndarray; sim(a, b) -> float; hear(path) -> str."""
import os, numpy as np, soundfile as sf, librosa, torch
import torch.nn.functional as F
from transformers import AutoFeatureExtractor, WavLMForXVector, WavLMConfig

_fe = _sv = _asr = None
_cache = {}


def load16(path):
    a, sr = sf.read(path, dtype='float32')
    a = a.mean(1) if a.ndim > 1 else a
    return librosa.resample(a, orig_sr=sr, target_sr=16000) if sr != 16000 else a


@torch.no_grad()
def emb(path_or_wav):
    global _fe, _sv
    if _sv is None:
        # transformers 5 will not fetch this repo's pytorch_model.bin, so the same files (HF revision feb593a6) are
        # downloaded to dl/wavlm and loaded here with torch.load(weights_only=True).
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl', 'wavlm')
        _fe = AutoFeatureExtractor.from_pretrained(d)
        _sv = WavLMForXVector(WavLMConfig.from_pretrained(d))
        sd = torch.load(os.path.join(d, 'pytorch_model.bin'), map_location='cpu', weights_only=True)
        mis, unexp = _sv.load_state_dict(sd, strict=False)
        mis = [k for k in mis if 'masked_spec_embed' not in k]
        if mis or unexp: print('[sv] missing', mis[:5], 'unexpected', unexp[:5])
        _sv.eval()
    key = path_or_wav if isinstance(path_or_wav, str) else None
    if key and key in _cache: return _cache[key]
    w = load16(path_or_wav) if isinstance(path_or_wav, str) else np.asarray(path_or_wav, dtype=np.float32)
    inp = _fe([w[:16000 * 20]], sampling_rate=16000, return_tensors='pt')
    e = F.normalize(_sv(input_values=inp['input_values']).embeddings.float(), dim=-1)[0].numpy()
    if key: _cache[key] = e
    return e


def sim(a, b):
    return float(np.dot(emb(a), emb(b)))


def hear(path):
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel('small', device='cpu', compute_type='int8')
    segs, _ = _asr.transcribe(load16(path), language='en', beam_size=5)
    return ' '.join(s.text.strip() for s in segs).strip()
