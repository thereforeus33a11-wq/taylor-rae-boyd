"""Stage B assembly (qwen-env via qpy.sh): Whisper each take, keep take 0 unless its WER fails wer_limit and take 1 is
better (as qwen_clone.py), then write stageb/aud/<prefix>_<id>.wav + _l<i>.wav (l0 = our L0 draw itself) and lines.json.
Usage: e1_assemble.py <prefix q|o> <draw id> [...]"""
import json, os, sys, shutil, numpy as np, soundfile as sf, librosa
sys.path.insert(0, '/workspace/taylor/accent'); sys.path.insert(0, '/workspace/taylor/accent/e1')
from common import LINES, write_audition
from wern import wer_of, wer_limit
from common_e1 import E1
from faster_whisper import WhisperModel
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
T, A = f'{E1}/stageb/takes', f'{E1}/stageb/aud'; os.makedirs(A, exist_ok=True)
shutil.copy('/workspace/taylor/accent/lines.json', f'{A}/lines.json')
mp = f'{A}/meta.json'; meta = json.load(open(mp)) if os.path.exists(mp) else {}
pre = sys.argv[1]


def load24(p):
    a, sr = sf.read(p, dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    return librosa.resample(a, orig_sr=sr, target_sr=24000) if sr != 24000 else a


for did in sys.argv[2:]:
    out, info = [load24(f'{E1}/l0/{did}.wav')], []
    for i in range(1, 7):
        c = []
        for t in (0, 1):
            w = load24(f'{T}/{pre}_{did}_t{t}_l{i}.wav')
            segs, _ = asr.transcribe(librosa.resample(w, orig_sr=24000, target_sr=16000), language='en', beam_size=5)
            h = ' '.join(s.text.strip() for s in segs); c.append((wer_of(LINES[i], h), h, w))
        k = 0 if c[0][0] <= wer_limit(LINES[i]) or c[0][0] <= c[1][0] else 1
        out.append(c[k][2]); info.append({'line': i, 'take': k, 'wer': round(c[k][0], 3), 'heard': c[k][1]})
    aid = f'{pre}_{did}'
    write_audition(A, aid, out, 24000)
    meta[aid] = {'draw': did, 'clone': 'qwen3-tts-12Hz-1.7B-Base ICL' if pre == 'q' else 'own model reference clone',
                 'lines_info': info}
    json.dump(meta, open(mp, 'w'), indent=1, ensure_ascii=False)
    print(aid, 'WERs', [x['wer'] for x in info], flush=True)
print('ASSEMBLE-DONE', flush=True)
