"""post_world_lh.py SRC_TAKES_DIR OUT_CFG PITCH_ST FORMANT [HUSK_DB]: the WORLD shift (same rules as mkrefs_shift.py) applied to the
ENGINE OUTPUT instead of the reference. Takes are first resampled to 24 kHz (soxr). help venv, CPU, parallel."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, '/workspace/taylor/voice11/build_lowher/pod')
from bl import TK, world_analyse, world_apply
src, cfg, st, fm = sys.argv[1].rstrip('/'), sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
LV = {'formant': fm, 'pitch_st': st, 'range': 1.0, 'ap_gamma': 1.0}
if len(sys.argv) > 5 and float(sys.argv[5]) > 0: LV['husk_db'] = float(sys.argv[5])
d = f'{TK}/{cfg}/{os.path.basename(src)}'; os.makedirs(d, exist_ok=True)


def one(p):
    x, sr = sf.read(p, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    if sr != 24000: x = librosa.resample(x, orig_sr=sr, target_sr=24000, res_type='soxr_vhq'); sr = 24000
    f0, sp, ap = world_analyse(x, sr)
    y, b, a = world_apply(x, sr, f0, sp, ap, LV)
    sf.write(f'{d}/{os.path.basename(p)}', y.astype(np.float32), sr, subtype='PCM_16')
    return os.path.basename(p), round(b, 1), round(a, 1)


if __name__ == '__main__':
    fs = sorted(glob.glob(f'{src}/l*_t*.wav'))
    with Pool(16) as pl: out = pl.map(one, fs)
    meta = json.load(open(f'{src}/meta.json'))
    for b, f0b, f0a in out:
        meta[b[:-4]]['post_world'] = {'tool': 'pyworld 0.3.5, 24 kHz, frame 5 ms', **LV, 'source_take': f'{src}/{b}', 'f0_before': f0b, 'f0_after': f0a}
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print('POST-DONE', cfg, len(out), flush=True)
