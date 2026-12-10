"""voice7 build step: shared paths, lines, sources and the variant recipes (pod side).
Real-person sources (all public domain / CC0, see voice7/SOURCES.json) are used only as references that are changed
(timbre change and/or blend) and then RE-PERFORMED by the teachers. No built-in teacher voice is ever used."""
import json, os, random
import numpy as np
W = '/workspace/taylor/voice7/build'
IN = f'{W}/in'                 # refs/<source>/*.flac (shortlist refs), svclips/<source>/*.flac (16 kHz clean clips)
R7 = f'{W}/refs7'              # variant references: refs7/<variant>/<drive>.wav (+ meta.json, ming cuts)
TK = f'{W}/takes'              # takes/<variant>/<teacher>/l<i>_t<k>.wav (+ meta.json)
RES = f'{W}/res'
for d in (R7, TK, RES): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{W}/pod/lines10.json'))
LINES, DRIVE, DRIVES = L10['lines'], L10['drive'], L10['drives']
DRIVE_LIST = ['sunny', 'tease', 'firm', 'flare', 'bright', 'sleepy', 'soft']

SRC = {   # source key -> shortlist id, refs folder, clip used as the performance for each drive
 'H': {'id': 'lv_hester', 'dir': 'lv_hester', 'ref': 'ref',
       'perf': {'sunny': 'ref', 'tease': 'emo_1_teasing', 'firm': 'emo_5_firm', 'flare': 'emo_3_exasperated',
                'bright': 'emo_4_delight', 'sleepy': 'emo_2_wry_tired', 'soft': 'ref'}},
 'G': {'id': 'globe:S_002191', 'dir': 'globe_S_002191', 'ref': 'ref', 'perf': {d: 'ref' for d in DRIVE_LIST}},
 'Y': {'id': 'globe:S_007685', 'dir': 'globe_S_007685', 'ref': 'ref', 'perf': {d: 'ref' for d in DRIVE_LIST}},
 'C': {'id': 'lv_castille', 'dir': 'lv_castille', 'ref': 'ref', 'perf': {d: 'ref' for d in DRIVE_LIST}},
 'D': {'id': 'lv_hendren', 'dir': 'lv_hendren', 'ref': 'ref', 'perf': {d: 'ref' for d in DRIVE_LIST}},
}
SV_DIRS = {'lv_hester': 'lv_hester', 'globe:S_002191': 'globe_S_002191', 'globe:S_007685': 'globe_S_007685',
           'lv_castille': 'lv_castille', 'lv_hendren': 'lv_hendren'}
MIX_PERF = {'sunny': ('G', 'ref'), 'firm': ('G', 'ref'), 'soft': ('G', 'ref'), 'tease': ('H', 'emo_1_teasing'),
            'flare': ('H', 'emo_3_exasperated'), 'bright': ('H', 'emo_4_delight'), 'sleepy': ('H', 'emo_2_wry_tired')}

# Pitch caps for the per-drive references (Hz). A reference whose median is above the cap gets a pitch-only lowering
# (Praat Change gender, formant 1.0, range 1.0) so takes stay near Taylor's register (VOICE_PROFILE: centre 185-210 Hz,
# teasing 2-3 st lower, sleepy lowest) and inside the 165-260 Hz screen. Never raised.
PITCH_CAP = {'sunny': 225, 'tease': 212, 'firm': 212, 'flare': 245, 'bright': 245, 'sleepy': 200, 'soft': 212}

# Candidate recipes. refcheck.py picks one candidate per variant (smallest change that is clearly not the source).
CANDS = {
 'hmod':   {'kind': 'V-mod', 'perf': {d: ('H', SRC['H']['perf'][d]) for d in DRIVE_LIST},
            'levels': {'L1': {'formant': 1.07, 'pitch_st': 0.5, 'range': 1.0}, 'L2': {'formant': 1.10, 'pitch_st': 1.0, 'range': 1.0}}},
 'gmod':   {'kind': 'V-mod', 'perf': {d: ('G', 'ref') for d in DRIVE_LIST},
            'levels': {'L1': {'formant': 1.06, 'pitch_st': 1.0, 'range': 1.25}, 'L2': {'formant': 1.09, 'pitch_st': 2.0, 'range': 1.25}}},
 'gyblend': {'kind': 'V-blend', 'perf': {d: ('G', 'ref') for d in DRIVE_LIST},
            'blends': {'B60': {'G': 0.6, 'Y': 0.4}, 'B50': {'G': 0.5, 'Y': 0.5}}},
 'hcblend': {'kind': 'V-blend', 'perf': {d: ('H', SRC['H']['perf'][d]) for d in DRIVE_LIST},
            'blends': {'B70': {'H': 0.7, 'C': 0.3}, 'B55': {'H': 0.55, 'C': 0.45}}},
 'ghblend': {'kind': 'V-blend', 'perf': MIX_PERF, 'blends': {'B50': {'G': 0.5, 'H': 0.5}}},
 'ghcblend': {'kind': 'V-blend', 'perf': MIX_PERF, 'blends': {'B3': {'G': 0.4, 'H': 0.35, 'C': 0.25}}},
 'gyblend2': {'kind': 'V-blend', 'perf': {d: ('G', 'ref') for d in DRIVE_LIST}, 'blends': {'B30': {'G': 0.3, 'Y': 0.7}}},
 'mixmod': {'kind': 'V-mod+blend', 'perf': MIX_PERF,
            'blends': {'B3': {'G': 0.4, 'Y': 0.3, 'H': 0.3}},
            'levels': {'L1': {'formant': 1.05, 'pitch_st': 1.0, 'range': 1.15}, 'L2': {'formant': 1.08, 'pitch_st': 1.5, 'range': 1.15}}},
}
TEACHERS = ['cbx', 'vox', 'ming']
TI = {'cbx': 0, 'vox': 1, 'ming': 2}
VI = {'hmod': 0, 'gmod': 1, 'gyblend': 2, 'hcblend': 3, 'mixmod': 4, 'ghblend': 5, 'gyblend2': 6, 'ctl_H': 8, 'ctl_G': 9, 'hmod2': 11, 'gmod2': 12, 'ghcblend': 13}
TAKES = 3


def seed_of(variant, teacher, line, take):
    """seed = 10000 + 1000*variant_index + 300*teacher_index + 10*line + take"""
    return 10000 + 1000 * VI[variant] + 300 * TI[teacher] + 10 * line + take


def seed_all(s):
    import torch
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s)


def src_clip(skey, clip):
    return f"{IN}/refs/{SRC[skey]['dir']}/{clip}.flac"


def src_text(skey, clip):
    return open(f"{IN}/refs/{SRC[skey]['dir']}/{clip}.txt").read().strip()


def chosen():
    """refs7/chosen.json: {variant: {'dir': refs7 subdir, ...}} written by refcheck.py / by hand."""
    return json.load(open(f'{R7}/chosen.json'))


def vref(variant, drive):
    """(wav, transcript, ming_cut_wav, ming_cut_text) of a variant's reference for one drive."""
    c = chosen()[variant]; d = f"{R7}/{c['dir']}"
    meta = json.load(open(f'{d}/meta.json'))
    r = meta['drives'][drive]
    return f"{d}/{r['file']}", r['text'], f"{d}/{r.get('ming_cut', r['file'])}", r.get('ming_text', r['text'])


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
