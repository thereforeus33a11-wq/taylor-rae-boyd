"""Native sample rate and effective audio bandwidth (highest frequency whose long-term level is within 50 dB of the
peak band, 250 Hz bins) of each sample. Usage: python -I bandwidth.py files.json out.json"""
import json, sys, subprocess, numpy as np
rows = json.load(open(sys.argv[1])); out = {}
for r in rows:
    sr = int(json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=sample_rate,codec_name',
                                        '-of', 'json', r['wav']], capture_output=True, text=True).stdout)['streams'][0]['sample_rate'])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', r['wav'], '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    n = 4096; fr = np.lib.stride_tricks.sliding_window_view(x, n)[::n // 2] * np.hanning(n)
    P = (np.abs(np.fft.rfft(fr, axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(n, 1 / sr)
    edges = np.arange(0, sr / 2, 250); lv = np.array([10 * np.log10(P[(f >= a) & (f < a + 250)].mean() + 1e-20) for a in edges])
    bw = float(edges[np.where(lv > lv.max() - 50)[0].max()] + 250)
    out[r['id']] = {'sample_rate_hz': sr, 'bandwidth_hz_50db': bw}
    print(r['id'], out[r['id']], flush=True)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
