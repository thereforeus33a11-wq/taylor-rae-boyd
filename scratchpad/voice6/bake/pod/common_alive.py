"""Shared bits for the voice6 "alive" teacher bake-off (pod side). DRAFT: written for the bake-off worker, not yet run.
Layout under R=/workspace/taylor/alive:
  scripts/   these files + lines10.json + blandness.py + wern.py
  design/    VoxCPM2 timbre draws vd_<desc>_k<k>.wav (+ meta.json), screen.json, top4/, master.wav, master.json
  refs/      mood reference draws <drive>_k<k>.wav (+ meta.json), picks.json, <drive>.wav (the chosen one per drive)
  takes/<arm>/l<i>_t<k>.wav (+ meta.json)    every take of every line
  aud/       <arm>_l<i>.wav (chosen take per line), <arm>.wav (joined, 0.8 s gaps), <arm>.json (metrics)
  logs/      one log per step
No real person's audio is used anywhere: the timbre is designed from text (VoxCPM2), every reference clip below is our
own generated audio, and every engine is always given one of those clips (never a built-in voice)."""
import json, os, random
import numpy as np

R = os.environ.get('ALIVE', '/workspace/taylor/alive')
S = f'{R}/scripts'
L10 = json.load(open(f'{S}/lines10.json'))
LINES, DRIVE, DRIVES, REF_TEXT = L10['lines'], L10['drive'], L10['drives'], L10['ref_text']
DRIVE_ORDER = L10['drive_order']
SEEDS = L10['seeds']
TAKES = int(os.environ.get('TAKES', SEEDS['takes']))
GAP_S = 0.8
MASTER = f'{R}/design/master.wav'


def seed_all(s):
    import torch
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s)


def arm_seed(arm, line, take):
    return SEEDS['arms'][arm] + 10 * line + take


def ref_wav(drive):
    """The chosen mood reference for a drive (refs/<drive>.wav, made by screen.py refs). Falls back to the master."""
    p = f'{R}/refs/{drive}.wav'
    return p if os.path.exists(p) else MASTER


def ref_txt(drive):
    """Exact words of refs/<drive>.wav: from refs/picks.json (screen.py refs), which knows when the master stood in."""
    pk = f'{R}/refs/picks.json'
    if os.path.exists(pk):
        p = json.load(open(pk))['picks'].get(drive)
        if p: return p['text']
    return REF_TEXT[drive] if os.path.exists(f'{R}/refs/{drive}.wav') else L10['design']['text']


def line_text(i, variant=None):
    """variant: None (plain text), 'turbo' (Chatterbox-Turbo tags), 'ming' (Ming tags), 'zonos_ipa' (IPA accent groups)."""
    return L10['variants'][variant][i] if variant else LINES[i]


def wanted(arm):
    """Lines to render: LINES_ONLY=0,3 limits a run (smoke tests)."""
    only = os.environ.get('LINES_ONLY')
    return [int(x) for x in only.split(',')] if only else list(range(len(LINES)))


def take_path(arm, i, k):
    d = f'{R}/takes/{arm}'; os.makedirs(d, exist_ok=True)
    return f'{d}/l{i}_t{k}.wav'


def save(path, wav, sr):
    import soundfile as sf
    w = np.asarray(wav, dtype=np.float32).reshape(-1)
    peak = float(np.abs(w).max()) if len(w) else 0.0
    if peak > 0.99: w = w * (0.99 / peak)          # no clipping; relative loudness inside one take is kept
    sf.write(path, w, sr)
    return round(len(w) / sr, 2)


def log_meta(arm, key, rec):
    p = f'{R}/takes/{arm}/meta.json'
    meta = json.load(open(p)) if os.path.exists(p) else {}
    meta[key] = rec
    json.dump(meta, open(p, 'w'), indent=1, ensure_ascii=False)


def todo(arm):
    """(line, take) pairs still missing for this arm (resume after a crash)."""
    return [(i, k) for i in wanted(arm) for k in range(TAKES) if not os.path.exists(take_path(arm, i, k))]


def write_audition(arm, wavs, sr):
    """aud/<arm>_l<i>.wav per line and aud/<arm>.wav joined with 0.8 s gaps (no per-line normalisation)."""
    import soundfile as sf
    d = f'{R}/aud'; os.makedirs(d, exist_ok=True)
    gap = np.zeros(int(sr * GAP_S), dtype=np.float32)
    ws = [np.asarray(w, dtype=np.float32).reshape(-1) for w in wavs]
    for i, w in enumerate(ws): sf.write(f'{d}/{arm}_l{i}.wav', w, sr)
    sf.write(f'{d}/{arm}.wav', np.concatenate([np.concatenate([w, gap]) for w in ws])[:-len(gap)], sr)
