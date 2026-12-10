"""Print a coarse F0 trace (0.1 s steps) of a time range of a file, to spot a lower (male) voice. Usage: f0_trace.py file start dur"""
import sys, subprocess, numpy as np, parselmouth
f, a, d = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
p = parselmouth.Sound(x, 16000).to_pitch_ac(time_step=0.05, pitch_floor=70, pitch_ceiling=500)
fr = p.selected_array['frequency']; t = p.xs()
rms = [np.sqrt(np.mean(x[int(max(0, tt - .025) * 16000):int((tt + .025) * 16000)] ** 2)) for tt in t]
print(' '.join(f"{a+tt:.2f}:{int(v)}{'' if r > 0.01 else '.'}" for tt, v, r in zip(t, fr, rms) if v > 0 or r > 0.01))
