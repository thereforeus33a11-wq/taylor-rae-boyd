"""voice13 shared constants (pod side). Everything written goes under /workspace/taylor/voice13. Earlier rounds are read only.
No folder named refs is ever listed or read: her side comes from the round-9 dataset clips (voice9/data/wavs, via
dataset_manifest.jsonl), cut and tagged here (her13.py)."""
import json, os, random, glob, subprocess, time
import numpy as np
V13 = '/workspace/taylor/voice13'; V12 = '/workspace/taylor/voice12'; V11 = '/workspace/taylor/voice11'
V10 = '/workspace/taylor/voice10'; V9 = '/workspace/taylor/voice9'
DATA = f'{V9}/data'
SRC = f'{V13}/sources'; BANK = f'{V13}/bank13'; BUILD = f'{V13}/build'; RES = f'{V13}/res'; TAK = f'{V13}/takes'
for d in (SRC, BANK, BUILD, RES, TAK): os.makedirs(d, exist_ok=True)
L10 = json.load(open(f'{V13}/lines10_him.json'))
LINES, DRIVE = L10['lines'], L10['drive']
NEUTRAL = ["The truck needs gas before we head out to the lake.",
           "I checked the weather, and it looks like rain by the evening.",
           "Turn left at the feed store, then keep going past the church.",
           "We ran out of coffee, so I picked some up on the way home.",
           "Ha! I can't believe the dog got out again.",
           "It's getting late, and I've got work early in the morning.",
           "The fence on the back side of the field needs fixing.",
           "Grab a chair and sit down, supper's almost ready.",
           "Honestly, I'm tired of driving into town for every little thing.",
           "Thank you for helping today. I couldn't have done it alone."]
BANK13 = {1: ('playful', "Well, ain't that something. I figured you'd come around sooner or later."),
          2: ('flirty', "You keep smiling like that and I'm going to start thinking you mean it."),
          3: ('tired', "Long day. My feet hurt, my back hurts, and the coffee quit working around noon."),
          4: ('fed-up', "I told them twice already. If they ask me again, I'm going home."),
          5: ('sincere', "I mean it. I'm glad you're here, and I'm not just saying that."),
          6: ('laugh', "Oh, hush! That is the funniest thing I've heard since Sunday."),
          7: ('proud', "Fixed it myself. Took all afternoon, but it runs better than new."),
          8: ('teasing', "Bless your heart, you really thought that was going to work."),
          9: ('calm', "Sit down a minute. The truck can wait, and so can the dishes."),
          10: ('annoyed', "Nope. Not today. Whoever parked behind me better move it."),
          11: ('warm', "Y'all stay for supper. There's a whole pot of beans on the stove."),
          12: ('thoughtful', "Funny how a little town gets quiet right after the rain.")}
MOODMAP = json.load(open(f'{V13}/build/moodmap13.json'))['test_line_to_bank'] if os.path.exists(f'{V13}/build/moodmap13.json') else None
NOTES = {'G': 'low, rough, a little hoarse, unhurried',
         'P': 'smooth, honeyed, deliberate, a performed Southern drawl, playful',
         'B': 'low and a little rough, smooth and deliberate delivery'}
CBX = {'G': {'exaggeration': 0.30, 'cfg_weight': 0.5}, 'P': {'exaggeration': 0.50, 'cfg_weight': 0.3}, 'B': {'exaggeration': 0.40, 'cfg_weight': 0.5}}
# timbres: (w_her, {partner: w}, prompt key, target Hz, formant)
TIMBRES = {'T0': (0.50, {'p345': 0.25, 'p301': 0.25}, 'p345hi', 130.0, 1.00),   # S0 content control: P_flat's MX8 base, dataset clips
           'T1': (0.50, {'p345': 0.25, 'p294': 0.25}, 'p345hi', 133.0, 1.00),
           'T2': (0.35, {'p227': 0.45, 'p294': 0.20}, 'p227hi', 135.0, 1.05),
           'T1m': (0.50, {'p345': 0.25, 'p294': 0.25}, 'p345hi', 145.0, None)}   # formant from acoustics13 (3.3)


def seed_of(tag, line, take):
    return 130000 + 1000 * (sum(map(ord, tag)) % 251) + 10 * line + take


def seed_all(s):
    import torch
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(s)


def save_wav(path, wav, sr):
    import soundfile as sf
    w = np.asarray(wav, dtype=np.float32).reshape(-1)
    peak = float(np.abs(w).max()) if len(w) else 0.0
    if peak > 0.99: w = w * (0.99 / peak)
    sf.write(path, w, sr, subtype='PCM_16')
    return round(len(w) / sr, 2), round(peak, 4)


def log_meta(d, key, rec):
    import fcntl
    p = f'{d}/meta.json'
    with open(f'{d}/.meta.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        meta = json.load(open(p)) if os.path.exists(p) else {}
        meta[key] = rec
        t = f'{p}.{os.getpid()}.tmp'
        json.dump(meta, open(t, 'w'), indent=1, ensure_ascii=False); os.replace(t, p)
        fcntl.flock(lk, fcntl.LOCK_UN)


def gpu_free_gb():
    o = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout
    return float(o.split()[0]) / 1024


def wait_gpu(need=10, tries=400):
    for _ in range(tries):
        f = gpu_free_gb()
        if f >= need: return f
        print(f'GPU busy: {f:.1f} GB free, waiting', flush=True); time.sleep(20)
    raise SystemExit('GPU stayed busy')


def world_shift(x, fs, st, formant):
    """pyworld: pitch x 2^(st/12), spectral envelope frequency axis x formant (world11m.py method)."""
    import pyworld as pw
    x = np.ascontiguousarray(x.astype(np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=60.0, f0_ceil=500.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    n = sp.shape[1]; k = np.arange(n)
    if formant != 1.0:
        src_k = np.clip(k / formant, 0, n - 1)
        sp = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0; f02 = f0.copy(); f02[v] = f0[v] * 2 ** (st / 12)
    y = pw.synthesize(np.ascontiguousarray(f02), np.ascontiguousarray(sp), np.ascontiguousarray(ap), fs, frame_period=5.0)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    return y[:len(x)]


def f0_median(path_or_x, sr=None):
    import parselmouth
    snd = parselmouth.Sound(path_or_x) if isinstance(path_or_x, str) else parselmouth.Sound(path_or_x, sampling_frequency=sr)
    f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']
    f = f[f > 0]
    return float(np.median(f)) if len(f) else float('nan'), f
