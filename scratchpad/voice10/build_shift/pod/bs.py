"""voice10 BUILD, recipe "shift" (pod side): shared paths, lines, per-line reference choice and the WORLD grid.
Source = her clean speech (voice9 data, CC BY). Her clips are only REFERENCES: WORLD moves pitch DOWN and the spectral
envelope (formants) DOWN together, toward an adult male vocal tract, and VoxCPM2 re-performs his 10 lines from them, so
her cadence and inflection carry over. No source audio is in any take."""
import json, os, random
import numpy as np
V9 = '/workspace/taylor/voice9'
V10 = '/workspace/taylor/voice10'
W = f'{V10}/build_shift'
POD = f'{W}/pod'
REFS_IN = f'{V9}/data/refs'           # her clean refs (24 kHz)
HER = f'{V9}/data/wavs'               # her 69 clean clips (distinctness)
RL = f'{W}/refs'                       # refs/<cfg>/<ref id>.wav (+ meta.json)
WA = f'{W}/world_an'                   # cached WORLD analysis of each ref
TK = f'{W}/takes'                      # takes/<cfg>/vox_<tag>/l<i>_t<k>.wav (+ meta.json)
RES = f'{W}/res'
for d in (RL, WA, TK, RES): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{V10}/lines10_him.json'))
LINES, DRIVE = L10['lines'], L10['drive']
REFTXT = json.load(open(f'{POD}/refs_text.json'))

# one reference per line, chosen by mood from her real speech (prep's suggested mood category)
LINE_REF = ['v9r_054',   # 0 warm hello (sunny)          <- calm/warm
            'v9r_026',   # 1 teasing / flirty            <- amused/playful
            'v9r_014',   # 2 blunt but sweet (firm)      <- emphatic/annoyed
            'v9r_002',   # 3 annoyed then over it        <- emphatic/annoyed, widest range
            'v9r_008',   # 4 laughing at gossip          <- lively/excited
            'v9r_053',   # 5 lazy late night             <- calm/warm, narrow range
            'v9r_019',   # 6 smug and wrong              <- thoughtful, matter-of-fact
            'v9r_007',   # 7 funny story from back home  <- lively/excited
            'v9r_036',   # 8 fed up                      <- emphatic/annoyed
            'v9r_041']   # 9 soft and caring             <- calm/warm
REF_IDS = sorted(set(LINE_REF))
SCREEN_LINES = [0, 4, 8]

# WORLD grid: pitch -4..-8 st x formant scale 0.86..0.77 (both DOWN), range 1.0 (her inflection kept), aperiodicity untouched
LEVELS = {'raw': None}
for st in (4, 5, 6, 7, 8):
    for fm in (0.86, 0.83, 0.80, 0.77):
        LEVELS[f'p{st}f{int(round(fm * 100))}'] = {'formant': fm, 'pitch_st': -float(st), 'range': 1.0, 'ap_gamma': 1.0}
# light pre-shift for the one "post" variant (render from lightly shifted refs, then WORLD-shift the engine output)
LEVELS['lite'] = {'formant': 0.93, 'pitch_st': -2.0, 'range': 1.0, 'ap_gamma': 1.0}
# added after the blind screen heard every grid point as a woman (even p8f77, and on content-neutral sentences): the same
# WORLD pass with her pitch range narrowed (range 0.75 around her median) and less breath noise (aperiodicity ** 2.0),
# to test whether intonation width + breathiness carry the woman read
for st, fm in ((8, 0.83), (7, 0.83)):
    LEVELS[f'p{st}f{int(round(fm * 100))}r75a20'] = {'formant': fm, 'pitch_st': -float(st), 'range': 0.75, 'ap_gamma': 2.0}
LEVEL_ORDER = list(LEVELS)


def ref_of(cfg, i):
    rid = LINE_REF[i]
    p = f'{REFS_IN}/{rid}.wav' if cfg == 'raw' else f'{RL}/{cfg}/{rid}.wav'
    return p, REFTXT[rid]['text']


def seed_of(cfg, line, take, tag):
    return 100000 + 1000 * LEVEL_ORDER.index(cfg) + (500 if tag != 'screen' else 0) + 10 * line + take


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


def world_apply(x, fs, f0, sp, ap, lv):
    """Formant scale (envelope frequency axis), log-F0 shift + range, aperiodicity ** ap_gamma; output RMS = input RMS."""
    import pyworld as pw
    n = sp.shape[1]; k = np.arange(n)
    src_k = np.clip(k / lv['formant'], 0, n - 1)
    sp2 = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0; med = np.median(f0[v]); f02 = f0.copy()
    f02[v] = np.exp(np.log(med) + lv['range'] * (np.log(f0[v]) - np.log(med)) + lv['pitch_st'] * np.log(2) / 12)
    ap2 = np.ascontiguousarray(np.clip(ap, 1e-6, 1.0) ** lv['ap_gamma'])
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
