"""voice12 shared paths, lines, delivery notes and the three base recipes (pod side). Earlier rounds are READ ONLY;
everything written goes under /workspace/taylor/voice12.
Bases (exact round-11 / round-10 recipes, inputs on the volume):
  MX6 = voice11 build_mix: refs t50_a145f102 (her 0.5 / p345 0.25 / p301 0.25 mix via the voice-conversion engine,
        WORLD +4.5 st, formants x1.02), drive map 'g', speech engine 2 ultimate clone, cfg 2.0, 10 steps, seeds seed_mx()
  MX8 = same, refs t50_a130 (WORLD +3.12 st, formants x1.00)
  C10 = voice10 build_shift 'shift_post7f86': her refs WORLD -2 st / formants x0.93 ('lite'), ultimate clone, cfg 2.0,
        10 steps, seeds seed_c10(); then WORLD on the engine output -5 st / formants x0.925 (24 kHz)
Source: the Southern speaker's clean speech (voice9/data, CC BY). Partners: VCTK 0.92 p345 and p301 (CC BY 4.0)."""
import json, os, random, glob, subprocess, time
import numpy as np
V12 = '/workspace/taylor/voice12'
V11 = '/workspace/taylor/voice11'
V10 = '/workspace/taylor/voice10'
V9 = '/workspace/taylor/voice9'
B = V12
DATA = f'{V9}/data'
REFS = f'{DATA}/refs'
HER_WAVS = sorted(glob.glob(f'{DATA}/wavs/*.wav'))
PSENTS = json.load(open(f'{V10}/strangers/partner_people.json'))['partner_sents_used']   # p345: 60 sentences (025+)
P2MAN = json.load(open(f'{V11}/partner2/manifest.json'))
P2SENTS = [s['file'] for s in P2MAN['sents'] if int(s['id'].split('_')[1]) >= 25 and s['dur_s'] >= 2.0][:60]   # p301: 60
RES = f'{V12}/res'
for d in (RES,): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{V12}/lines10_him.json'))
LINES, DRIVE = L10['lines'], L10['drive']

# ---- deliveries (style notes for the engine's controllable clone; short and plain) ----
NOTES = {'G': 'low, rough, a little hoarse, unhurried',
         'P': 'smooth, honeyed, deliberate, a performed Southern drawl, playful',
         'B': 'low and a little rough, smooth and deliberate delivery'}

# ---- MX6 / MX8 (voice11 build_mix, c11m.py + render11m.py) ----
MX_RB = f'{V11}/build_mix/refs'
MX_TK = f'{V11}/build_mix/takes'
MX_CFG = {'MX6': 't50_a145f102', 'MX8': 't50_a130'}
PERF_A = {'sunny': 'v9r_029', 'tease': 'v9r_026', 'firm': 'v9r_037', 'flare': 'v9r_002', 'bright': 'v9r_046',
          'sleepy': 'v9r_019', 'soft': 'v9r_053'}
PERF_H = dict(PERF_A, sunny='v9r_054', firm='v9r_033', sleepy='v9r_044')
PERF_G = dict(PERF_H, bright='v9r_008')


def seed_mx(v, line, take):   # render11m.py: vidx = 400 + sum(map(ord, v)) % 97; seed_of(vidx, i, k)
    return 100000 + 1000 * (400 + sum(map(ord, v)) % 97) + 10 * line + take


def mx_ref(v, i):
    rid = PERF_G[DRIVE[i]]
    return f'{MX_RB}/{MX_CFG[v]}/{rid}.wav', ref_text(rid), rid


# ---- round-10 C (voice10 build_shift, bs.py) ----
C10_RL = f'{V10}/build_shift/refs/lite'
C10_TK_LITE = f'{V10}/build_shift/takes/lite/vox_full'
C10_TK_POST = f'{V10}/build_shift/takes/post_shift_post7f86/vox_full'
C10_LINE_REF = ['v9r_054', 'v9r_026', 'v9r_014', 'v9r_002', 'v9r_008', 'v9r_053', 'v9r_019', 'v9r_007', 'v9r_036', 'v9r_041']
C10_REFTXT = json.load(open(f'{V10}/build_shift/pod/refs_text.json'))
C10_PRE = {'formant': 0.93, 'pitch_st': -2.0, 'range': 1.0, 'ap_gamma': 1.0}
C10_POST = {'formant': 0.925, 'pitch_st': -5.0, 'range': 1.0, 'ap_gamma': 1.0}
C10_LEVEL_INDEX_LITE = 21   # bs.py LEVEL_ORDER.index('lite'): raw + 20 grid points before it


def seed_c10(line, take, tag='full'):
    return 100000 + 1000 * C10_LEVEL_INDEX_LITE + (500 if tag != 'screen' else 0) + 10 * line + take


def c10_ref(i):
    rid = C10_LINE_REF[i]
    return f'{C10_RL}/{rid}.wav', C10_REFTXT[rid]['text'], rid


def ref_text(rid):
    for r in json.load(open(f'{DATA}/refs_manifest.json')):
        if r['id'] == rid: return r['text']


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
    o = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout
    return float(o.split()[0]) / 1024


def wait_gpu(need=30, tries=240):
    for _ in range(tries):
        f = gpu_free_gb()
        if f >= need: return f
        print(f'GPU busy: {f:.1f} GB free, waiting', flush=True); time.sleep(30)
    raise SystemExit('GPU stayed busy')


# ---- WORLD (bs.py world_analyse / world_apply, unchanged) ----
def world_analyse(x, fs):
    import pyworld as pw
    x = np.ascontiguousarray(x.astype(np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=75.0, f0_ceil=600.0, frame_period=5.0)
    return f0, pw.cheaptrick(x, f0, t, fs), pw.d4c(x, f0, t, fs)


def world_apply(x, fs, f0, sp, ap, lv):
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
