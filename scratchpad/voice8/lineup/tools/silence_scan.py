"""Per-MP3 silence scan: share of 100 ms frames above thresholds and the longest quiet run.
Usage: python -I silence_scan.py file.mp3 [...]"""
import subprocess, sys
import numpy as np
SR = 44100
for p in sys.argv[1:]:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32)
    n = SR // 10; k = len(x) // n
    rms = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-12)
    def longest(th):
        best = cur = 0
        for v in rms:
            cur = cur + 1 if v < th else 0
            best = max(best, cur)
        return best / 10
    print('%-24s share>-45 %.2f  >-55 %.2f  >-65 %.2f  longest<-55dBFS %.1fs  median frame %.1f dBFS  noise floor(p5) %.1f' % (
        p.split('/')[-1], (rms > -45).mean(), (rms > -55).mean(), (rms > -65).mean(), longest(-55), np.median(rms), np.percentile(rms, 5)))
