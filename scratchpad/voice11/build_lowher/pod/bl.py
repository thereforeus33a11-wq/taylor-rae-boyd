"""voice11 BUILD, recipe "lowher" (pod side): shared paths, lines, per-line reference choice and the WORLD grid.
Source = her clean speech (voice9 data, CC BY). Her clips are only REFERENCES: WORLD lowers pitch and the spectral envelope
(formants) gently (gentler than round 10's C), optionally adds a little breath noise in the lower bands (huskiness), and
speech engine 2 re-performs his 10 lines from them, so her cadence and inflection carry over. No source audio is in any take.
Copied from round 10's build_shift/pod/bs.py; changes: paths, the husky reference per line, the grid, the husk option."""
import json, os, random
import numpy as np
V9 = '/workspace/taylor/voice9'
V11 = '/workspace/taylor/voice11'
W = f'{V11}/build_lowher'
POD = f'{W}/pod'
REFS_IN = f'{V9}/data/refs'           # her clean refs (24 kHz)
HER = f'{V9}/data/wavs'               # her 69 clean clips (distinctness)
RL = f'{W}/refs'                       # refs/<cfg>/<ref id>.wav (+ meta.json)
WA = f'{W}/world_an'                   # cached WORLD analysis of each ref
TK = f'{W}/takes'                      # takes/<cfg>/vox_<tag>/l<i>_t<k>.wav (+ meta.json)
RES = f'{W}/res'
for d in (RL, WA, TK, RES): os.makedirs(d, exist_ok=True)
L11 = json.load(open(f'{V11}/lines10_him.json'))
LINES, DRIVE = L11['lines'], L11['drive']
REFTXT = json.load(open(f'{POD}/refs_text.json'))

# one reference per line, chosen by mood AND by low/husky rank among her 20 engine refs (prep/her_low_husky_clips.json,
# refs20.rank_combined: 044 052 033 053 054 041 037 015 035 029 008 ...)
LINE_REF = ['v9r_054',   # 0 warm hello (sunny)          <- calm/warm, gruff rank 5
            'v9r_033',   # 1 teasing / flirty            <- amused/playful, gruff rank 3
            'v9r_035',   # 2 blunt but sweet (firm)      <- emphatic, gruff rank 9
            'v9r_037',   # 3 annoyed then over it        <- emphatic, gruff rank 7
            'v9r_029',   # 4 laughing at gossip          <- lively/excited, gruff rank 10 (most fry of the lively refs)
            'v9r_044',   # 5 lazy late night             <- thoughtful, gruffest (fry 0.19)
            'v9r_052',   # 6 smug and wrong              <- thoughtful, gruff rank 2
            'v9r_008',   # 7 funny story from back home  <- lively/excited, husky rank 2
            'v9r_002',   # 8 fed up                      <- emphatic/annoyed
            'v9r_015']   # 9 soft and caring             <- calm/warm, husky rank 1 (lowest HNR of the 20)
REF_IDS = sorted(set(LINE_REF))
SCREEN_LINES = [0, 4, 8]

# grid: total pitch -3/-4/-5 st x formant scale 0.95/0.92/0.89, all on the reference (range 1.0 = her inflection kept)
LEVELS = {'raw': None}
for st in (3, 4, 5):
    for fm in (0.95, 0.92, 0.89):
        LEVELS[f'p{st}f{int(round(fm * 100))}'] = {'formant': fm, 'pitch_st': -float(st), 'range': 1.0, 'ap_gamma': 1.0}
# husk: aperiodicity raised by husk_db (dB) below 2 kHz, tapering (raised cosine) to 0 dB at 4.5 kHz, capped at -1 dB
for st, fm in ((4, 0.92), (4, 0.89), (5, 0.92), (5, 0.89)):
    for h in (5, 10):
        LEVELS[f'p{st}f{int(round(fm * 100))}h{h}'] = {'formant': fm, 'pitch_st': -float(st), 'range': 1.0, 'ap_gamma': 1.0, 'husk_db': float(h)}
# light pre-shift for the split variants (render from lightly shifted refs, then WORLD on the engine output)
LEVELS['lite'] = {'formant': 0.95, 'pitch_st': -2.0, 'range': 1.0, 'ap_gamma': 1.0}
# added after the ref measures: +5 dB moved her refs' HNR by only ~0.1 dB and +10 dB by ~0.25 dB (CPPS -0.6 dB), so h5 is
# not rendered and stronger raises are screened (appended so the earlier levels keep their seeds)
for st, fm in ((4, 0.92), (4, 0.89), (5, 0.92), (5, 0.89)):
    LEVELS[f'p{st}f{int(round(fm * 100))}h20'] = {'formant': fm, 'pitch_st': -float(st), 'range': 1.0, 'ap_gamma': 1.0, 'husk_db': 20.0}
for st, fm in ((4, 0.89), (5, 0.89)):
    LEVELS[f'p{st}f{int(round(fm * 100))}h30'] = {'formant': fm, 'pitch_st': -float(st), 'range': 1.0, 'ap_gamma': 1.0, 'husk_db': 30.0}
# EXTENSION (after the screen): every point of the requested grid failed the distinctness gate (her ECAPA outlier z 3.0-6.0
# over the strangers; she was the nearest person every time), so the grid is extended just far enough to clear it while
# staying gentler than round 10's C (-7 st, x0.86): -5/-6 st with formants x0.89-0.86, with and without the h20 husk
for st, fm in ((5, 0.86), (6, 0.89), (6, 0.86)):
    for h in (0, 20):
        LEVELS[f'p{st}f{int(round(fm * 100))}' + (f'h{h}' if h else '')] = {'formant': fm, 'pitch_st': -float(st), 'range': 1.0, 'ap_gamma': 1.0, **({'husk_db': float(h)} if h else {})}
LEVELS['liteh20'] = {'formant': 0.95, 'pitch_st': -2.0, 'range': 1.0, 'ap_gamma': 1.0, 'husk_db': 20.0}
LEVEL_ORDER = list(LEVELS)
HUSK_LO, HUSK_HI = 2000.0, 4500.0


def ref_of(cfg, i):
    rid = LINE_REF[i]
    p = f'{REFS_IN}/{rid}.wav' if cfg == 'raw' else f'{RL}/{cfg}/{rid}.wav'
    return p, REFTXT[rid]['text']


def seed_of(cfg, line, take, tag):
    base = LEVEL_ORDER.index(cfg) if cfg in LEVEL_ORDER else 90 + sum(map(ord, cfg)) % 9
    return 300000 + 1000 * base + (500 if tag != 'screen' else 0) + 10 * line + take


def seed_all(s):
    import torch
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s)


def save_take(path, wav, sr):
    import soundfile as sf
    w = np.asarray(wav, dtype=np.float32).reshape(-1)
    peak = float(np.abs(w).max()) if len(w) else 0.0
    if peak > 0.99: w = w * (0.99 / peak)
    sf.write(path, w, sr, subtype='PCM_16')
    return round(len(w) / sr, 2), round(peak, 4)


def log_meta(d, key, rec):
    p = f'{d}/meta.json'
    meta = json.load(open(p)) if os.path.exists(p) else {}
    meta[key] = rec
    json.dump(meta, open(p + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(p + '.tmp', p)


def husk_weight(n, fs):
    f = np.arange(n) * (fs / 2.0) / (n - 1)
    w = np.ones(n)
    mid = (f > HUSK_LO) & (f < HUSK_HI)
    w[mid] = 0.5 * (1 + np.cos(np.pi * (f[mid] - HUSK_LO) / (HUSK_HI - HUSK_LO)))
    w[f >= HUSK_HI] = 0.0
    return w


def world_apply(x, fs, f0, sp, ap, lv):
    """Formant scale (envelope frequency axis), log-F0 shift + range, aperiodicity ** ap_gamma, optional husk (dB raise of
    the aperiodicity in the lower bands); output RMS = input RMS."""
    import pyworld as pw
    n = sp.shape[1]; k = np.arange(n)
    src_k = np.clip(k / lv['formant'], 0, n - 1)
    sp2 = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0; med = np.median(f0[v]); f02 = f0.copy()
    f02[v] = np.exp(np.log(med) + lv['range'] * (np.log(f0[v]) - np.log(med)) + lv['pitch_st'] * np.log(2) / 12)
    ap2 = np.clip(ap, 1e-6, 1.0) ** lv['ap_gamma']
    if lv.get('husk_db'):
        db = 20 * np.log10(ap2) + lv['husk_db'] * husk_weight(n, fs)[None, :]
        ap2 = 10 ** (np.minimum(db, -1.0) / 20)
        ap2 = np.where(20 * np.log10(np.clip(ap, 1e-6, 1.0)) > -1.0, np.clip(ap, 1e-6, 1.0), ap2)  # never lower what was already noisier
    ap2 = np.ascontiguousarray(ap2)
    y = pw.synthesize(np.ascontiguousarray(f02), sp2, ap2, fs, frame_period=5.0)[:len(x)]
    rx, ry = np.sqrt(np.mean(x ** 2)), np.sqrt(np.mean(y ** 2))
    if ry > 0: y = y * (rx / ry)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    return y, float(med), float(np.median(f02[v]))


def world_analyse(x, fs):
    import pyworld as pw
    x = np.ascontiguousarray(x.astype(np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=75.0, f0_ceil=600.0, frame_period=5.0)
    return f0, pw.cheaptrick(x, f0, t, fs), pw.d4c(x, f0, t, fs)
