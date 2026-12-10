"""Kokoro-82M (repo ONNX model_quantized.onnx, CPU) from a phoneme string, the way kokoro-js does it on the phone:
tokenizer.json's normalizer deletes every symbol outside the vocab (silently; vocab_check.mjs verified which), the ids
are wrapped in $...$, and the style row is the token count (generate_from_ids). Output 24 kHz float32."""
import json
import numpy as np, onnxruntime as ort

KOKORO = '/home/user/kyoko-agent/taylor/live/vendor/kokoro'
SR = 24000
_vocab = json.load(open(f'{KOKORO}/models/kokoro/tokenizer.json'))['model']['vocab']
_sess, _voices = None, {}


def ids_for(ph):
    kept = [_vocab[c] for c in ph if c in _vocab]
    dropped = [c for c in ph if c not in _vocab]
    return kept[:510], dropped


def render(ph, voice='af_taylor', speed=1.0):
    global _sess
    if _sess is None:
        so = ort.SessionOptions(); so.intra_op_num_threads = 4
        _sess = ort.InferenceSession(f'{KOKORO}/models/kokoro/onnx/model_quantized.onnx', so, providers=['CPUExecutionProvider'])
    if voice not in _voices:
        _voices[voice] = np.fromfile(f'{KOKORO}/voices/{voice}.bin', dtype=np.float32).reshape(-1, 256)
    ids, dropped = ids_for(ph)
    n = len(ids)
    style = _voices[voice][min(max(n, 0), 509)][None, :]
    wav = _sess.run(None, {'input_ids': np.array([[0] + ids + [0]], dtype=np.int64), 'style': style,
                           'speed': np.array([speed], dtype=np.float32)})[0][0]
    return wav.astype(np.float32), n, dropped
