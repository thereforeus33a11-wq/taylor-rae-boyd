"""F0 stats per file: python -I f0stats.py <wav|flac|mp3> [start dur] ... prints median F0, p10, p90, st-sd, voiced fraction."""
import sys, subprocess, tempfile, os, json
import numpy as np, parselmouth
def load(p, st=None, du=None):
    tmp = tempfile.mktemp(suffix='.wav')
    cmd = ['ffmpeg', '-v', 'error', '-y'] + (['-ss', str(st), '-t', str(du)] if st is not None else []) + ['-i', p, '-ac', '1', '-ar', '16000', tmp]
    subprocess.run(cmd, check=True); s = parselmouth.Sound(tmp); os.remove(tmp); return s
def stats(s):
    f = s.to_pitch_ac(time_step=0.01, pitch_floor=75, pitch_ceiling=600).selected_array['frequency']
    v = f[f > 0]
    if len(v) < 20: return {'voiced': 0}
    st = 12 * np.log2(v / np.median(v))
    return {'f0_med': round(float(np.median(v)), 1), 'p10': round(float(np.percentile(v, 10)), 1), 'p90': round(float(np.percentile(v, 90)), 1),
            'st_sd': round(float(np.std(st)), 2), 'range_st_p5_p95': round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1),
            'voiced': round(len(v) / len(f), 2), 'dur': round(s.duration, 1)}
if __name__ == '__main__':
    a = sys.argv[1:]
    print(json.dumps(stats(load(a[0], *(a[1:3] if len(a) >= 3 else [])))))
