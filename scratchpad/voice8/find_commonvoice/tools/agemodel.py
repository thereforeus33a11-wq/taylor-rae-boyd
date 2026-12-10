# Copied read-only from voice8/meter/agemodel.py (sibling meter agent) on 2026-12-08 for measurement only.
"""Speech age / gender estimate with audeering wav2vec2-large-robust-6-ft-age-gender, run in plain numpy on CPU.

MEASURING TOOL ONLY. The model weights are licensed CC BY-NC-SA 4.0 (audeering GmbH). We use the model only to measure how
old a recording sounds. It is never used to make, train, adapt or condition a voice, it is not shipped in any app, and
its outputs are not used as training targets. The weights are streamed from Hugging Face into RAM on each run (nothing is
written to disk) unless a local copy is given with --age-weights / AGE_WEIGHTS.

Architecture re-implemented from the model card and the transformers Wav2Vec2 (stable-layer-norm) code: 7-layer conv
feature encoder with layer norm, feature projection, weight-normed grouped positional conv, 6 pre-LN transformer layers,
final layer norm, mean pooling, then two heads (age: dense-tanh-linear, output x100 = years; gender: softmax over
female / male / child).
"""
import json, os, struct, urllib.request
import numpy as np
from scipy.special import erf

URL = 'https://huggingface.co/audeering/wav2vec2-large-robust-6-ft-age-gender/resolve/main/model.safetensors'
LICENCE = 'CC BY-NC-SA 4.0 (https://huggingface.co/audeering/wav2vec2-large-robust-6-ft-age-gender); measurement only'
SR = 16000


def _read(src):
    if src.startswith('http'):
        with urllib.request.urlopen(src, timeout=600) as r:
            return r.read()
    with open(src, 'rb') as f:
        return f.read()


def load_weights(src=None):
    src = src or os.environ.get('AGE_WEIGHTS') or URL
    buf = _read(src)
    n = struct.unpack('<Q', buf[:8])[0]
    head = json.loads(buf[8:8 + n])
    W = {}
    for k, v in head.items():
        if k == '__metadata__':
            continue
        assert v['dtype'] == 'F32', v['dtype']
        a, b = v['data_offsets']
        W[k] = np.frombuffer(buf, dtype=np.float32, count=(b - a) // 4, offset=8 + n + a).reshape(v['shape'])
    return W


def gelu(x):
    return (0.5 * x * (1.0 + erf(x / np.float32(np.sqrt(2.0))))).astype(np.float32)


def layer_norm(x, g, b, eps=1e-5):
    m = x.mean(-1, keepdims=True)
    v = ((x - m) ** 2).mean(-1, keepdims=True)
    return ((x - m) / np.sqrt(v + eps)) * g + b


def conv1d(x, w, b, stride):
    """x: (T, Cin) -> (Tout, Cout); w: (Cout, Cin, k)."""
    cout, cin, k = w.shape
    win = np.lib.stride_tricks.sliding_window_view(x, k, axis=0)[::stride]  # (Tout, Cin, k)
    out = win.reshape(win.shape[0], cin * k) @ w.reshape(cout, cin * k).T
    return out + b


class AgeGender:
    def __init__(self, src=None):
        self.W = W = load_weights(src)
        p = 'wav2vec2.encoder.pos_conv_embed.conv.'
        v, g = W[p + 'weight_v'], W[p + 'weight_g']
        self.pos_w = (g * v / np.sqrt((v.astype(np.float64) ** 2).sum(axis=(0, 1), keepdims=True))).astype(np.float32)
        self.nl = len({k.split('.')[3] for k in W if k.startswith('wav2vec2.encoder.layers.')})

    def encode(self, x):
        W = self.W
        x = ((x - x.mean()) / np.sqrt(x.var() + 1e-7)).astype(np.float32)
        h = x[:, None]
        for i, (k, s) in enumerate(zip((10, 3, 3, 3, 3, 2, 2), (5, 2, 2, 2, 2, 2, 2))):
            p = f'wav2vec2.feature_extractor.conv_layers.{i}.'
            h = conv1d(h, W[p + 'conv.weight'], W[p + 'conv.bias'], s)
            h = gelu(layer_norm(h, W[p + 'layer_norm.weight'], W[p + 'layer_norm.bias']))
        p = 'wav2vec2.feature_projection.'
        h = layer_norm(h, W[p + 'layer_norm.weight'], W[p + 'layer_norm.bias'])
        h = h @ W[p + 'projection.weight'].T + W[p + 'projection.bias']
        # positional conv: kernel 128, padding 64, 16 groups, drop last output frame (SamePad), GELU
        T = h.shape[0]
        hp = np.pad(h, ((64, 64), (0, 0)))
        pos = np.empty_like(h)
        G, cg = 16, 1024 // 16
        for gi in range(G):
            sl = slice(gi * cg, (gi + 1) * cg)
            pos[:, sl] = conv1d(hp[:, sl], self.pos_w[sl], W['wav2vec2.encoder.pos_conv_embed.conv.bias'][sl], 1)[:T]
        h = h + gelu(pos)
        for li in range(self.nl):
            p = f'wav2vec2.encoder.layers.{li}.'
            r = h
            a = layer_norm(h, W[p + 'layer_norm.weight'], W[p + 'layer_norm.bias'])
            q = (a @ W[p + 'attention.q_proj.weight'].T + W[p + 'attention.q_proj.bias']) * np.float32(64 ** -0.5)
            kk = a @ W[p + 'attention.k_proj.weight'].T + W[p + 'attention.k_proj.bias']
            vv = a @ W[p + 'attention.v_proj.weight'].T + W[p + 'attention.v_proj.bias']
            q, kk, vv = (z.reshape(T, 16, 64).transpose(1, 0, 2) for z in (q, kk, vv))
            sc = q @ kk.transpose(0, 2, 1)
            sc = np.exp(sc - sc.max(-1, keepdims=True))
            sc /= sc.sum(-1, keepdims=True)
            o = (sc @ vv).transpose(1, 0, 2).reshape(T, 1024)
            h = r + (o @ W[p + 'attention.out_proj.weight'].T + W[p + 'attention.out_proj.bias'])
            f = layer_norm(h, W[p + 'final_layer_norm.weight'], W[p + 'final_layer_norm.bias'])
            f = gelu(f @ W[p + 'feed_forward.intermediate_dense.weight'].T + W[p + 'feed_forward.intermediate_dense.bias'])
            h = h + (f @ W[p + 'feed_forward.output_dense.weight'].T + W[p + 'feed_forward.output_dense.bias'])
        h = layer_norm(h, W['wav2vec2.encoder.layer_norm.weight'], W['wav2vec2.encoder.layer_norm.bias'])
        return h.mean(0)

    def head(self, z, name):
        W = self.W
        y = np.tanh(z @ W[name + '.dense.weight'].T + W[name + '.dense.bias'])
        return y @ W[name + '.out_proj.weight'].T + W[name + '.out_proj.bias']

    def predict(self, x):
        z = self.encode(x)
        age = float(self.head(z, 'age')[0]) * 100.0
        g = self.head(z, 'gender').astype(np.float64)
        g = np.exp(g - g.max()); g /= g.sum()
        return {'age_years': age, 'p_female': float(g[0]), 'p_male': float(g[1]), 'p_child': float(g[2])}


def speech_chunks(x, chunk_s=8.0, max_chunks=8, min_rms_db=-35.0):
    """Split a 16 kHz signal into chunks of active speech (skips near-silent chunks)."""
    n = int(chunk_s * SR)
    if len(x) <= n:
        return [x]
    starts = list(range(0, len(x) - n // 2, n))
    pk = np.max(np.abs(x)) + 1e-9
    ch = []
    for s in starts:
        c = x[s:s + n]
        if len(c) < SR * 2:
            continue
        if 20 * np.log10(np.sqrt(np.mean(c ** 2)) / pk + 1e-12) >= min_rms_db:
            ch.append(c)
    if len(ch) > max_chunks:
        idx = np.linspace(0, len(ch) - 1, max_chunks).round().astype(int)
        ch = [ch[i] for i in idx]
    return ch or [x[:n]]


def estimate(model, x):
    """Median over speech chunks; returns age in years, child / female probability and chunk spread."""
    res = [model.predict(c.astype(np.float32)) for c in speech_chunks(x)]
    ages = np.array([r['age_years'] for r in res])
    return {'dnn_age_years': round(float(np.median(ages)), 2),
            'dnn_age_iqr': round(float(np.subtract(*np.percentile(ages, [75, 25]))), 2),
            'dnn_p_child': round(float(np.median([r['p_child'] for r in res])), 4),
            'dnn_p_child_max': round(float(np.max([r['p_child'] for r in res])), 4),
            'dnn_p_female': round(float(np.median([r['p_female'] for r in res])), 4),
            'dnn_chunks': len(res)}
