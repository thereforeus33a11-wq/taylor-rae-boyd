"""voice9 BUILD, recipe "light": shared paths, lines, per-line reference choice and WORLD levels (pod side).
Source = lineup Voice 02 (her clean speech in /workspace/taylor/voice9/data). Her clips are only REFERENCES: they get a
small WORLD timbre change (formant scale + small pitch offset, no range stretch, no breath change) and the engine then
re-performs every line from them. No source audio is in any take."""
import json, os, random
import numpy as np
V9 = '/workspace/taylor/voice9'
W = f'{V9}/build_light'
POD = f'{W}/pod'
REFS_IN = f'{V9}/data/refs'           # her clean refs (24 kHz)
HER = f'{V9}/data/wavs'               # her 69 clean dataset clips (for distinctness)
RL = f'{W}/refs'                       # refs/<cfg>/<ref id>.wav (+ meta.json)
TK = f'{W}/takes'                      # takes/<cfg>/<engine>/l<i>_t<k>.wav (+ meta.json)
RES = f'{W}/res'
for d in (RL, TK, RES): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{POD}/lines10.json'))
LINES, DRIVE, DRIVES = L10['lines'], L10['drive'], L10['drives']
REFTXT = json.load(open(f'{POD}/refs_text.json'))

# one reference per line, chosen by mood from her real speech (labels from the data stage)
LINE_REF = ['v9r_029',   # 0 warm hello (sunny)            <- lively/excited
            'v9r_026',   # 1 teasing                        <- amused/playful
            'v9r_014',   # 2 blunt but sweet (firm)         <- emphatic
            'v9r_002',   # 3 bad bike (flare)               <- emphatic/annoyed, widest pitch range
            'v9r_008',   # 4 gossip laugh (bright)          <- lively/excited
            'v9r_053',   # 5 lazy porch (sleepy)            <- calm/warm
            'v9r_046',   # 6 confident and wrong (sunny)    <- lively/excited
            'v9r_007',   # 7 funny story (bright)           <- lively/excited
            'v9r_036',   # 8 annoyed at customer (flare)    <- emphatic/annoyed
            'v9r_041']   # 9 soft and caring (soft)         <- calm/warm
REF_IDS = sorted(set(LINE_REF))

# WORLD ladder: formant x1.03 upward in 0.02 steps (cap 1.12), pitch +0.5 st, range 1.0, aperiodicity untouched
LEVELS = {'raw': None}
for f in (1.03, 1.05, 1.07, 1.09, 1.11, 1.12):
    LEVELS[f'f{int(round(f * 100))}p05'] = {'formant': f, 'pitch_st': 0.5, 'range': 1.0, 'ap_gamma': 1.0}
# same top levels with pitch +1 st (the recipe allows +0 to +1 st); added after the +0.5 st ladder failed the outlier rule
for f in (1.11, 1.12):
    LEVELS[f'f{int(round(f * 100))}p10'] = {'formant': f, 'pitch_st': 1.0, 'range': 1.0, 'ap_gamma': 1.0}
# diagnostics (added after the meter flagged every WORLD level, even x1.03, as possibly a minor while the plain clone was
# not): WORLD resynthesis with no change, WORLD pitch only, and the same formant levels with Praat 'Change gender' (PSOLA,
# the voice7 mkrefs_mod.py tool) instead of WORLD
LEVELS['w100p00'] = {'formant': 1.0, 'pitch_st': 0.0, 'range': 1.0, 'ap_gamma': 1.0}
LEVELS['w100p05'] = {'formant': 1.0, 'pitch_st': 0.5, 'range': 1.0, 'ap_gamma': 1.0}
for f in (1.07, 1.12):
    LEVELS[f'pr{int(round(f * 100))}p05'] = {'tool': 'praat', 'formant': f, 'pitch_st': 0.5, 'range': 1.0}
# probe the other direction (the user: "we can mod it either way"): every upward WORLD level that passes the outlier rule
# also makes the age model hear a child, so formants DOWN with pitch +1 st (WORLD, same rules otherwise)
for f in (0.95, 0.92, 0.89, 0.87, 0.85):
    LEVELS[f'd{int(round(f * 100))}p10'] = {'formant': f, 'pitch_st': 1.0, 'range': 1.0, 'ap_gamma': 1.0}
LEVEL_ORDER = list(LEVELS)


def ref_of(cfg, i):
    rid = LINE_REF[i]
    p = f'{REFS_IN}/{rid}.wav' if cfg == 'raw' else f'{RL}/{cfg}/{rid}.wav'
    return p, REFTXT[rid]['text']


def seed_of(cfg, eng, line, take, mode):
    return 90000 + 1000 * LEVEL_ORDER.index(cfg) + 500 * ('cbx' == eng) + 100 * mode + 10 * line + take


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
