"""voice11 VERIFY: Whisper large-v3 (CPU, int8) WER per line on the lines cut from the packed MP3s.
Same decoding settings and text normaliser as the round-11 judge's pod run (language en, beam 5, no VAD).
Also runs the Starting_point clip (host-voice / music words check) and flags non-speech tokens.
Usage: HF_HOME=... python -I wer11.py lines10_him.json work_dir starting_point.mp3 out.json"""
import json, re, sys, time, subprocess
import numpy as np, wave
from faster_whisper import WhisperModel


def load16(f):
    with wave.open(f, 'rb') as w:
        assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
        return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float32) / 32768.0


def dec16(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').copy()


L10 = json.load(open(sys.argv[1]))['lines']
W, SP, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
SUB = [(r"\bin'(?=\s|$)", 'in'), (r"(\w)in'(?=\s|$)", r'\1ing'), (r'\bya\b', 'you'), (r'\bye\b', 'you'), (r'\byer\b', 'your'),
       (r"'em\b", 'them'), (r"\b'?til+\b", 'till'), (r'\buntil\b', 'till'), (r'\bwelp\b', 'well'), (r'\bgotta\b', 'got to'),
       (r'\bwanna\b', 'want to'), (r'\bgonna\b', 'going to'), (r'\bfixin\b', 'fixing'), (r'\bdarlin\b', 'darling'),
       (r'\bnothin\b', 'nothing'), (r'\bok\b', 'okay'), (r"\bain't\b", 'aint'), (r'\byall\b', "y'all")]


def norm(t):
    t = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', t.lower())
    t = t.replace('’', "'").replace('-', ' ')
    t = re.sub(r"[^a-z0-9' ]", ' ', t)
    t = ' ' + re.sub(r'\s+', ' ', t).strip() + ' '
    for a, b in SUB: t = re.sub(a, b, t)
    t = re.sub(r"(?<!\w)'|'(?!\w)", ' ', t)
    return ' '.join(w for w in t.split() if not re.fullmatch(r'(ha)+|ah+|oh+h|hm+|mm+|uh+|um+|hah+', w))


def wer(r, h):
    r, h = r.split(), h.split()
    d = np.zeros((len(r) + 1, len(h) + 1), dtype=int)
    d[:, 0] = np.arange(len(r) + 1); d[0, :] = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[len(r), len(h)] / max(1, len(r))


asr = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
res = {}
for X in ('A', 'B', 'C'):
    per = []
    for i in range(10):
        f = f'{W}/{X}_l{i + 1:02d}_16k.wav'
        t0 = time.time()
        segs, info = asr.transcribe(load16(f), language='en', beam_size=5, vad_filter=False)
        segs = list(segs)
        hyp = ' '.join(s.text.strip() for s in segs)
        r, h = norm(L10[i]), norm(hyp)
        w = round(wer(r, h) if h else 1.0, 3)
        nonspeech = [s.text for s in segs if re.search(r'\[|\(|♪|music', s.text, re.I)]
        per.append({'line': i + 1, 'wer': w, 'asr': hyp, 'min_no_speech_prob': round(min(s.no_speech_prob for s in segs), 3) if segs else None,
                    'nonspeech_tokens': nonspeech, 'secs': round(time.time() - t0, 1)})
        print(X, i + 1, w, hyp, flush=True)
    res[X] = {'per_line': per, 'wer_max': max(p['wer'] for p in per), 'wer_mean': round(float(np.mean([p['wer'] for p in per])), 3),
              'lines_over_015': [p['line'] for p in per if p['wer'] > 0.15], 'pass': all(p['wer'] <= 0.15 for p in per)}
    json.dump(res, open(OUT, 'w'), indent=1)
segs, info = asr.transcribe(dec16(SP), language='en', beam_size=5, vad_filter=False, word_timestamps=True)
segs = list(segs)
res['starting_point'] = {'text': ' '.join(s.text.strip() for s in segs),
                         'segments': [[round(s.start, 2), round(s.end, 2), s.text.strip(), round(s.no_speech_prob, 3)] for s in segs]}
print('SP', res['starting_point']['text'], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
print('WER-DONE', flush=True)
