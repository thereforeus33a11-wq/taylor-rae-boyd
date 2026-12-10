"""Timing files (PLAN13 7A; help venv, GPU; -I). For each packed line: the phone-voice phoneme units (phon13.py output) are
force-aligned to the audio with a phoneme-level CTC aligner (facebook/wav2vec2-xlsr-53-espeak-cv-ft, Apache-2.0, espeak IPA
set; torchaudio forced_align), constrained to that unit string. Acoustic units are grouped greedily into the aligner's
tokens (longest match <= 3 codepoints; a few espeak symbols missing from its set are mapped to the nearest one, see SUBST);
a token covering several units is split evenly across them ("split": true). Stress marks take 1 frame from the vowel
they mark; the length mark shares its vowel's token; spaces and punctuation take the pause between words (at least 1 frame).
Every boundary sits on the 256/22050 s frame grid; units are contiguous and >= 1 frame; lead_in and tail cover the rest.
Second aligner (check, different family): Whisper large-v3 word timestamps (cross-attention DTW); word boundaries compared.
Usage: align13.py JOBS.json   JOBS = [{"wav": path, "key": phon key, "out": json path, "check": bool}]   PHON=phon json path"""
import json, os, sys, re, unicodedata
import numpy as np, torch, torchaudio, librosa, soundfile as sf
from transformers import AutoProcessor, Wav2Vec2ForCTC
HOP, FSR = 256, 22050; FR = HOP / FSR
dev = 'cuda'
MID = 'facebook/wav2vec2-xlsr-53-espeak-cv-ft'
proc = AutoProcessor.from_pretrained(MID); model = Wav2Vec2ForCTC.from_pretrained(MID).to(dev).eval()
VOC = proc.tokenizer.get_vocab(); BLANK = proc.tokenizer.pad_token_id
SUBST = {'ᵻ': 'ɪ', 'ɐ': 'ʌ', 'ɚ': 'ɚ', 'ɾ': 'ɾ', 'ʔ': 'ʔ', 'r': 'ɹ', 'g': 'ɡ', 'ɝ': 'ɜ', 'ɫ': 'l', 'ɬ': 'l', 'ç': 'h'}
PH = json.load(open(os.environ['PHON']))
CHK = []
asr = None


def tokenize(units):
    """acoustic unit indices -> list of (token_id, [unit idx...]) grouped within words (never across a space/punct)."""
    toks = []; i = 0; n = len(units)
    while i < n:
        u = units[i]
        if u['kind'] != 'ph': i += 1; continue
        best = None
        for L in (3, 2, 1):
            idx = []; j = i; s = ''
            while j < n and len(idx) < L:
                if units[j]['kind'] == 'ph': s += units[j]['ph']; idx.append(j)
                elif units[j]['kind'] in ('len',): s += units[j]['ph']; idx.append(j)
                else: break
                j += 1
            if len(idx) == L or (L == 1 and idx):
                for cand in (s, s.replace('ː', '')):
                    if cand in VOC: best = (VOC[cand], idx); break
                    c2 = ''.join(SUBST.get(c, c) for c in cand)
                    if c2 in VOC: best = (VOC[c2], idx); break
            if best: break
        if best:
            toks.append(best); i = best[1][-1] + 1
        else:
            if toks: toks[-1][1].append(i)   # unknown symbol: shares the previous token
            i += 1
    return toks


def frames_of(units, toks, spans, dur, sr_sec):
    """unit boundaries in frames on the 256/22050 grid."""
    nU = len(units); st = [None] * nU; en = [None] * nU
    for (tid, idx), (a, b) in zip(toks, spans):
        k = len(idx); w = (b - a) / k
        for m, ui in enumerate(idx):
            st[ui] = a + m * w; en[ui] = a + (m + 1) * w
            if k > 1: units[ui]['split'] = True
    # stress marks: 1 frame at the start of the marked vowel
    for i, u in enumerate(units):
        if u['kind'] == 'stress':
            nxt = next((j for j in range(i + 1, nU) if st[j] is not None), None)
            if nxt is not None: st[i] = st[nxt]; en[i] = st[nxt] + FR; st[nxt] = en[i]
    # spaces / punctuation: the gap between neighbours
    for i, u in enumerate(units):
        if st[i] is None:
            prv = next((en[j] for j in range(i - 1, -1, -1) if en[j] is not None), None)
            nxt = next((st[j] for j in range(i + 1, nU) if st[j] is not None), None)
            a = prv if prv is not None else (nxt - FR if nxt is not None else 0.0)
            b = nxt if nxt is not None else a + FR
            st[i], en[i] = a, max(b, a)
    # to frame grid, contiguous, >= 1 frame
    b = [int(round(st[0] / FR))]
    for i in range(nU):
        e = int(round(en[i] / FR)); e = max(e, b[-1] + 1); b.append(e)
    # contiguous: unit i = [b[i], b[i+1]]; tie start of each to previous end
    maxf = int(np.floor(dur / FR))
    if b[-1] > maxf:   # squeeze from the end if rounding ran past the audio
        over = b[-1] - maxf
        for i in range(nU, 0, -1):
            if over <= 0: break
            room = b[i] - b[i - 1] - 1
            take = min(room, over); b[i:] = [x - take for x in b[i:]]; over -= take
    return b


FAIL = []


def do(job):
    global asr
    P = PH[job['key']]; units = [dict(u) for u in P['units']]
    x, sr = sf.read(job['wav'], dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    dur = len(x) / sr
    x16 = librosa.resample(x, orig_sr=sr, target_sr=16000)
    with torch.inference_mode():
        inp = proc(x16, sampling_rate=16000, return_tensors='pt').input_values.to(dev)
        lp = torch.log_softmax(model(inp).logits, -1)
    toks = tokenize(units)
    tgt = torch.tensor([[t for t, _ in toks]], dtype=torch.int32, device=dev)
    ali, sc = torchaudio.functional.forced_align(lp, tgt, blank=BLANK)
    ali = ali[0].cpu().numpy(); fsec = dur / lp.shape[1]
    runs = []
    f = 0
    while f < len(ali):
        if ali[f] == BLANK: f += 1; continue
        g = f
        while g + 1 < len(ali) and ali[g + 1] == ali[f]: g += 1
        runs.append((f, g + 1)); f = g + 1
    # forced_align can give a repeated token as two runs separated by blank: the number of runs equals the number of tokens
    assert len(runs) == len(toks), (job['key'], len(runs), len(toks))
    # a token runs from its first frame to the next token's first frame inside a word; at a word edge it ends after its run + 1
    st0 = [r[0] * fsec for r in runs]; en0 = [r[1] * fsec for r in runs]
    for j in range(len(toks) - 1):
        last_u, next_u = toks[j][1][-1], toks[j + 1][1][0]
        if all(units[q]['kind'] in ('ph', 'len', 'stress') for q in range(last_u + 1, next_u)):
            en0[j] = st0[j + 1]
        else:
            en0[j] = min(st0[j + 1], en0[j] + 0.04)
    en0[-1] = min(dur, en0[-1] + 0.04)
    b = frames_of(units, toks, list(zip(st0, en0)), dur, fsec)
    out = []
    for i, u in enumerate(units):
        e = {'ph': u['ph'], 'stress': u['stress'], 't0': round(b[i] * FR, 4), 't1': round(b[i + 1] * FR, 4), 'frames': b[i + 1] - b[i],
             'word': u['word'], 'kind': u['kind'], 'sent': u['sent']}
        if u.get('split'): e['split'] = True
        out.append(e)
    words = []
    for wi, w in enumerate(P['words']):
        us = [o for o in out if o['word'] == wi]
        if us: words.append({'w': w, 't0': us[0]['t0'], 't1': us[-1]['t1']})
    t_end = out[-1]['t1']
    rec = {'format': 'taylor-phon-1', 'source': 'aligned', 'text': job['text'],
           'phonemizer': {'engine': 'espeak-ng', 'voice': 'en-us', 'rules': 'piper-1.x', 'word_map': P['word_map']},
           'audio': {'file': job['file'], 'path': job['wav'], 'sample_rate': sr, 'duration_s': round(dur, 4)},
           'frame': {'hop_length': HOP, 'frame_sample_rate': FSR, 'frame_ms': round(FR * 1000, 2)},
           'lead_in_s': [0.0, out[0]['t0']], 'phonemes': out, 'words': words, 'tail_s': [t_end, round(dur, 4)]}
    gaps = [abs(out[i + 1]['t0'] - out[i]['t1']) for i in range(len(out) - 1)]
    rec['checks'] = {'coverage_ok': len(words) == len(P['words']), 'min_phone_ms': round(min(o['frames'] for o in out) * FR * 1000, 1),
                     'contiguous': max(gaps or [0]) < 1e-6, 'end_within_frame': (dur - t_end) >= -FR and out[-1]['t1'] <= dur + 1e-6,
                     'n_units': len(out), 'n_tokens_aligned': len(toks)}
    if job.get('check'):
        if asr is None:
            from faster_whisper import WhisperModel
            asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
        ww = [w for s in asr.transcribe(job['wav'], language='en', beam_size=5, word_timestamps=True)[0] for w in s.words]
        norm = lambda t: re.sub(r"[^a-z0-9']", '', t.lower())
        diffs = []; k = 0
        for w in words:
            for j in range(k, min(k + 4, len(ww))):
                if norm(ww[j].word) == norm(w['w']):
                    diffs += [abs(ww[j].start - w['t0']), abs(ww[j].end - w['t1'])]; k = j + 1; break
        rec['check_second_aligner'] = {'matched_words': len(diffs) // 2, 'median_boundary_diff_ms': round(float(np.median(diffs)) * 1000, 1) if diffs else None}
        CHK.append({'key': job['key'], **rec['check_second_aligner']})
    os.makedirs(os.path.dirname(job['out']), exist_ok=True)
    json.dump(rec, open(job['out'], 'w'), ensure_ascii=False, indent=1)
    print(job['out'], rec['checks'], rec.get('check_second_aligner', ''), flush=True)


for job in json.load(open(sys.argv[1])):
    try: do(job)
    except Exception as ex:
        FAIL.append({'out': job['out'], 'error': repr(ex)[:300]}); print('FAIL', job['out'], repr(ex)[:300], flush=True)
json.dump(FAIL, open(os.environ.get('CHKOUT', 'align_check.json').replace('.json', '_fail.json'), 'w'), indent=1)
if CHK:
    med = float(np.median([c['median_boundary_diff_ms'] for c in CHK if c['median_boundary_diff_ms'] is not None]))
    json.dump({'lines': CHK, 'median_of_line_medians_ms': round(med, 1), 'target_ms': 25, 'pass': med < 25,
               'second_aligner': 'Whisper large-v3 word timestamps (cross-attention DTW)'}, open(os.environ.get('CHKOUT', 'align_check.json'), 'w'), indent=1)
    print('ALIGN-CHECK', round(med, 1), flush=True)
print('ALIGN13-DONE', flush=True)
