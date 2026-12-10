"""Reference-level distinctness check + Ming prompt cuts (help venv).
For each refs7/<dir>: ECAPA / WavLM centroid of its reference clips vs each source centroid; F0 medians.
Same-speaker bar at reference level: the source's own unmodified shortlist clips (same clip set) vs its centroid.
Ming cuts: Whisper word times -> a 4-8 s cut ending at a word (prefer punctuation), written as <file>_ming.wav (44.1 kHz)."""
import glob, json, os, sys
import numpy as np, librosa, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import IN, R7, RES, SRC, SV_DIRS
from svemb import embed, centroid, cos, f0_median
from faster_whisper import WhisperModel
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
C = {M: {k: np.array(v) for k, v in np.load(f'{RES}/cents_{M}.npy', allow_pickle=True).item().items()} for M in ('ecapa', 'wavlm')}
out = json.load(open(f'{RES}/refcheck.json')) if os.path.exists(f'{RES}/refcheck.json') else {'dirs': {}, 'source_refs': {}}
# same-speaker at reference level: each source's own ref clip set
for s, sid in (('H', 'lv_hester'), ('G', 'globe:S_002191'), ('Y', 'globe:S_007685'), ('C', 'lv_castille'), ('D', 'lv_hendren')):
    if sid in out['source_refs']: continue
    fs = [f for f in sorted(glob.glob(f"{IN}/refs/{SRC[s]['dir']}/*.flac")) if 'enhanced' not in f and sf.info(f).duration >= 2.5]
    es = [embed(f) for f in fs]
    out['source_refs'][sid] = {M: {t: round(cos(centroid([e[M] for e in es]), C[M][t]), 4) for t in C[M]} for M in ('ecapa', 'wavlm')}
    out['source_refs'][sid]['n'] = len(fs)


def ming_cut(path):
    segs, _ = asr.transcribe(path, language='en', beam_size=5, word_timestamps=True)
    words = [w for s in segs for w in s.words]
    best = None
    for j, w in enumerate(words):
        if 4.0 <= w.end <= 8.0:
            score = (2 if w.word.strip()[-1:] in '.!?' else 1 if w.word.strip()[-1:] in ',;' else 0, w.end)
            if best is None or score > best[0]: best = (score, j)
    if best is None:
        j = len(words) - 1
    else:
        j = best[1]
    end = min(words[j].end + 0.15, librosa.get_duration(path=path))
    text = ''.join(w.word for w in words[:j + 1]).strip()
    y, sr = librosa.load(path, sr=44100, mono=True)
    o = path[:-4] + '_ming.wav'; sf.write(o, y[:int(end * 44100)], 44100, subtype='PCM_16')
    return os.path.basename(o), text, round(end, 2)


dirs = sys.argv[1].split(',') if len(sys.argv) > 1 else sorted(os.path.basename(d) for d in glob.glob(f'{R7}/*@*'))
for sub in dirs:
    d = f'{R7}/{sub}'; meta = json.load(open(f'{d}/meta.json'))
    files = sorted({r['file'] for r in meta['drives'].values()})
    es = {f: embed(f'{d}/{f}') for f in files}
    rec = {'files': files, 'f0': {f: round(f0_median(f'{d}/{f}'), 1) for f in files}}
    for M in ('ecapa', 'wavlm'):
        c = centroid([e[M] for e in es.values()])
        rec[M] = {t: round(cos(c, C[M][t]), 4) for t in C[M]}
    cuts = {}
    for f in files:
        cuts[f] = ming_cut(f'{d}/{f}')
    for drive, r in meta['drives'].items():
        r['ming_cut'], r['ming_text'], r['ming_cut_s'] = cuts[r['file']]
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    out['dirs'][sub] = rec
    print(sub, 'F0', rec['f0'], '\n   ecapa', rec['ecapa'], '\n   wavlm', rec['wavlm'], flush=True)
json.dump(out, open(f'{RES}/refcheck.json', 'w'), indent=1)
print('source refs (same-speaker at ref level):', json.dumps(out['source_refs'], indent=0))
print('REFCHECK-DONE', flush=True)
