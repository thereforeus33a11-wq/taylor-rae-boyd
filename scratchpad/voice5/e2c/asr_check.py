"""Listen-check proxy (E2a's asr_check.py, generalised to any variant tags): every per-line wav decodes, and
faster-whisper (small, CPU int8) hears the line's words. WER is reported, not used to reject (the accent itself costs
WER: "My eyes" -> "My ass"). Usage: python asr_check.py <phonemes.json> <aud dir> <out.json> <tag> [<tag> ...]"""
import json, sys, re, subprocess
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
src, aud, outp, tags = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
rows = json.load(open(src))
m = WhisperModel('small', device='cpu', compute_type='int8')
norm = lambda t: re.sub(r"[^a-z' ]", ' ', t.lower().replace("in'", 'ing').replace('’', "'")).split()
def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[len(h)] / max(1, len(r))
try: out = json.load(open(outp))
except FileNotFoundError: out = {}
for v in tags:
    ws = []
    for r in rows:
        f = f'{aud}/{v}_l{r["i"]}.wav'
        a, sr = sf.read(f)
        pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                           capture_output=True, check=True).stdout, dtype=np.float32)
        segs, _ = m.transcribe(pcm, language='en', beam_size=5)
        hyp = ' '.join(s.text.strip() for s in segs)
        w = wer(r['norm'], hyp); ws.append(w)
        out[f'{v}_l{r["i"]}'] = {'sr': sr, 'dur': round(len(a) / sr, 2), 'wer': round(w, 3), 'hyp': hyp}
        print(v, r['i'], f'{len(a)/sr:.1f}s', f'WER {w:.2f}', '|', hyp, flush=True)
    out[v + '_mean_wer'] = round(sum(ws) / len(ws), 3)
    print(v, 'mean WER', out[v + '_mean_wer'], flush=True)
json.dump(out, open(outp, 'w'), indent=1)
