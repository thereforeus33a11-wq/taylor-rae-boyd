"""voice10 build_blend: shared paths, lines, her drive references, seeds (pod side).
Source: the Southern speaker's clean speech (voice9/data, CC BY). Blend partner: VCTK 0.92 p345 (CC BY 4.0, 22, M, anonymous).
Her performances are kept as references; ChatterboxVC moves their timbre toward the blend of her and the partner; the
engine re-performs every line of his. No built-in engine voice is ever used."""
import json, os, random, glob
import numpy as np
B = '/workspace/taylor/voice10/build_blend'
V10 = '/workspace/taylor/voice10'
DATA = '/workspace/taylor/voice9/data'
REFS = f'{DATA}/refs'
HER_WAVS = sorted(glob.glob(f'{DATA}/wavs/*.wav'))
PCLIPS = sorted(glob.glob(f'{V10}/partner/clips/p345_c*.wav'))
PSENTS = json.load(open(f'{V10}/strangers/partner_people.json'))['partner_sents_used']   # 60 sentences (025+), gate-1 person
RB = f'{B}/refs_blend'      # refs_blend/<cfg>/<ref>.wav + blend.pt + meta.json
TK = f'{B}/takes'           # takes/<variant>/cbx/l<i>_t<k>.wav (+ meta.json)
RES = f'{B}/res'
PK = f'{B}/pack'
for d in (RB, TK, RES, PK): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{V10}/lines10_him.json'))
LINES, DRIVE = L10['lines'], L10['drive']
DRIVES = json.load(open(f'{B}/scripts/drives_cbx.json'))['drives']
DRIVE_LIST = ['sunny', 'tease', 'firm', 'flare', 'bright', 'sleepy', 'soft']
# her performance for each drive (round 9 choice: her own clean refs, chosen by pitch range and rate)
PERF = {'sunny': 'v9r_029', 'tease': 'v9r_026', 'firm': 'v9r_037', 'flare': 'v9r_002', 'bright': 'v9r_046',
        'sleepy': 'v9r_019', 'soft': 'v9r_053'}
REF_IDS = ['v9r_007', 'v9r_008', 'v9r_029', 'v9r_046', 'v9r_026', 'v9r_033', 'v9r_015', 'v9r_041', 'v9r_053', 'v9r_054',
           'v9r_002', 'v9r_014', 'v9r_035', 'v9r_036', 'v9r_037', 'v9r_013', 'v9r_017', 'v9r_019', 'v9r_044', 'v9r_052']
PROMPT_HER = 'v9r_041'      # her part of the S3Gen blend prompt (calm, most typical of her)
TAKES = 3
F0_LO, F0_HI = 125.0, 165.0   # his target speaking F0 (light tenor / light baritone)


def ref_text(rid):
    for r in json.load(open(f'{DATA}/refs_manifest.json')):
        if r['id'] == rid: return r['text']


def seed_of(vidx, line, take):
    return 100000 + 1000 * vidx + 10 * line + take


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


def gpu_free_gb():
    import subprocess
    o = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout
    return float(o.split()[0]) / 1024


def wait_gpu(need=30, tries=120):
    import time
    for _ in range(tries):
        f = gpu_free_gb()
        if f >= need: return f
        print(f'GPU busy: {f:.1f} GB free, waiting', flush=True); time.sleep(30)
    raise SystemExit('GPU stayed busy')
