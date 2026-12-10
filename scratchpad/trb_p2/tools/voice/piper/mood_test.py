"""Speak held-out lines in every mood the way the phone does: the phone's own phoneme ids (test_ids_v2.tsv, made by
ids_v2.mjs), one sentence at a time through ONNX Runtime, joined by 0.12 s of silence (piper.js synth), over a small
grid of runtime settings, so mood_check.py can pick each mood's settings by ear-proxy (Whisper + the meter).
Usage: python mood_test.py <model.onnx> <model.onnx.json> <test_lines_v2.tsv> <test_ids_v2.tsv> <out dir>
Out: <out>/<mood>/n<noise>_l<length>_w<noise_w>/<id>.wav and <out>/grid.json."""
import itertools, json, os, sys, time
import numpy as np, onnxruntime as ort, soundfile as sf

model, cfg_path, lines_path, ids_path, out = sys.argv[1:6]
cfg = json.load(open(cfg_path, encoding='utf-8'))
sr = cfg['audio']['sample_rate']; pmap = cfg['phoneme_id_map']; spk = cfg.get('speaker_id_map') or {}
so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('THREADS', '4'))
sess = ort.InferenceSession(model, so, providers=['CPUExecutionProvider'])
has_sid = 'sid' in [i.name for i in sess.get_inputs()]
mood_of = {l.split('\t')[0]: l.split('\t')[1] for l in open(lines_path, encoding='utf-8') if l.strip()}
sents = {}
for l in open(ids_path, encoding='utf-8'):
    if not l.strip(): continue
    k, _, ph = l.rstrip('\n').split('\t')
    sents[k] = ph.split(' | ')                         # the phone synthesizes each sentence on its own


def ids_of(phones):                                    # PiperVoice.ids(): ^ _ (p _)* $
    out_ = list(pmap['^']) + list(pmap['_'])
    for p in phones:
        if p in pmap: out_ += pmap[p] + pmap['_']
    return out_ + list(pmap['$'])


# multi-speaker: the mood embedding already sets tempo, so only the noise knobs are searched; single-speaker: tempo too
NOISE = [0.5, 0.667, 0.8]; NOISE_W = [0.6, 0.8, 1.0]
LENGTH = [1.0] if (has_sid and spk) else [0.9, 1.0, 1.12]
grid = list(itertools.product(NOISE, LENGTH, NOISE_W))
t0, n_audio = time.time(), 0.0
for k, mood in sorted(mood_of.items(), key=lambda x: x[1]):
    if k not in sents: continue
    for ns, ls, nw in grid:
        d = f'{out}/{mood}/n{ns}_l{ls}_w{nw}'; os.makedirs(d, exist_ok=True)
        chunks = []
        for s in sents[k]:
            ids = ids_of(list(s))
            feeds = {'input': np.array([ids], dtype=np.int64), 'input_lengths': np.array([len(ids)], dtype=np.int64),
                     'scales': np.array([ns, ls, nw], dtype=np.float32)}
            if has_sid: feeds['sid'] = np.array([spk.get(mood, 0)], dtype=np.int64)
            chunks += [sess.run(None, feeds)[0].reshape(-1), np.zeros(int(sr * 0.12), dtype=np.float32)]
        a = np.concatenate(chunks[:-1]) if chunks else np.zeros(1, dtype=np.float32)
        sf.write(f'{d}/{k}.wav', a, sr); n_audio += len(a) / sr
json.dump({'grid': grid, 'moods': sorted(set(mood_of.values())), 'speaker_id_map': spk, 'has_sid': has_sid},
          open(f'{out}/grid.json', 'w'), indent=1)
el = time.time() - t0
print(f'mood_test: {len(grid)} settings x {len(sents)} lines, {n_audio:.0f} s of audio in {el:.0f} s '
      f'(real-time factor {el / max(1, n_audio):.3f} on this CPU)')
