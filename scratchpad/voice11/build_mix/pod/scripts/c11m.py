"""voice11 build_mix: shared paths, lines, her drive references, seeds (pod side). Round 10's A family (blend_vox50f),
nudged toward a low, slightly gruff, gender-ambiguous adult voice.
Source: the Southern speaker's clean speech (voice9/data, CC BY). Timbre partners: VCTK 0.92 p345 (CC BY 4.0, 22, M) and
VCTK 0.92 p301 (CC BY 4.0, 23, F, American, North Carolina), both anonymous.
Round-10 files (vectors, the p345 prompt) are only read. Everything written goes under /workspace/taylor/voice11/build_mix."""
import json, os, random, glob
import numpy as np
B = '/workspace/taylor/voice11/build_mix'
V10 = '/workspace/taylor/voice10'
V11 = '/workspace/taylor/voice11'
V10RB = f'{V10}/build_blend/refs_blend'          # read only: vectors.pt (her + p345), prompts/p_hi_w20.wav
DATA = '/workspace/taylor/voice9/data'
REFS = f'{DATA}/refs'
HER_WAVS = sorted(glob.glob(f'{DATA}/wavs/*.wav'))
PCLIPS = sorted(glob.glob(f'{V10}/partner/clips/p345_c*.wav'))
PSENTS = json.load(open(f'{V10}/strangers/partner_people.json'))['partner_sents_used']   # p345: 60 sentences (025+)
P2MAN = json.load(open(f'{V11}/partner2/manifest.json'))
P2SENTS = [s['file'] for s in P2MAN['sents'] if int(s['id'].split('_')[1]) >= 25 and s['dur_s'] >= 2.0][:60]   # p301: 60 (025+)
RB = f'{B}/refs'            # refs/<cfg>/<ref>.wav + blend.pt + meta.json
TK = f'{B}/takes'           # takes/<variant>/vox/l<i>_t<k>.wav (+ meta.json)
RES = f'{B}/res'
PK = f'{B}/pack'
for d in (RB, TK, RES, PK): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{V11}/lines10_him.json'))
LINES, DRIVE = L10['lines'], L10['drive']
# A's performance per drive (round 9/10 choice) and the husky remap: three drives moved to her gruffest refs
# (prep/her_low_husky_clips.json refs20 rank: v9r_044 1st, v9r_033 3rd, v9r_054 5th; v9r_053 already 4th).
PERF_A = {'sunny': 'v9r_029', 'tease': 'v9r_026', 'firm': 'v9r_037', 'flare': 'v9r_002', 'bright': 'v9r_046',
          'sleepy': 'v9r_019', 'soft': 'v9r_053'}
PERF_H = dict(PERF_A, sunny='v9r_054', firm='v9r_033', sleepy='v9r_044')
# 'g' = husky remap + bright drive moved from v9r_046 to v9r_008 (her excited 'we can do this' ref, husky rank 2 of the
# 20 refs by HNR/CPPS): in MX2/MX3 every take of the bright lines (5 and 8) jumped into her register (178-273 Hz).
PERF_G = dict(PERF_H, bright='v9r_008')
PERFS = {'a': PERF_A, 'h': PERF_H, 'g': PERF_G}
REF_IDS = ['v9r_007', 'v9r_008', 'v9r_029', 'v9r_046', 'v9r_026', 'v9r_033', 'v9r_015', 'v9r_041', 'v9r_053', 'v9r_054',
           'v9r_002', 'v9r_014', 'v9r_035', 'v9r_036', 'v9r_037', 'v9r_013', 'v9r_017', 'v9r_019', 'v9r_044', 'v9r_052']
TAKES = 3
F0_LO, F0_HI = 125.0, 150.0   # round-11 target speaking F0 (low, ambiguous)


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


def wait_gpu(need=30, tries=240):
    import time
    for _ in range(tries):
        f = gpu_free_gb()
        if f >= need: return f
        print(f'GPU busy: {f:.1f} GB free, waiting', flush=True); time.sleep(30)
    raise SystemExit('GPU stayed busy')
