"""Cut a 20-26 s sample of one LibriVox reader's liveliest clean speech from one section MP3, streamed into memory.
python -I make_sample.py <url> <search_from_s> <search_to_s> <out.wav> [--at START] [--len SECONDS] [--kbps 64|128]
Scores 22-26 s windows that start and end in pauses: pitch movement (semitone SD of F0) and voiced share; drops windows with
pauses > 1.3 s and windows where much of the speech sits far below her own median pitch (put-on male character voices).
Output: mono 24 kHz 16-bit WAV, loudness-normalised to -18 LUFS (ffmpeg loudnorm, two-pass, linear). Prints JSON."""
import sys, os, json, subprocess, hashlib, argparse
import numpy as np
import parselmouth

ap = argparse.ArgumentParser()
ap.add_argument('url'); ap.add_argument('t0', type=float); ap.add_argument('t1', type=float); ap.add_argument('out')
ap.add_argument('--at', type=float, default=None); ap.add_argument('--len', type=float, default=None)
ap.add_argument('--kbps', type=int, default=None)
a = ap.parse_args()
u = a.url.replace('http://www.archive.org', 'https://archive.org').replace('https://www.archive.org', 'https://archive.org')
kb = a.kbps or (128 if '128kb' in u or not u.endswith('_64kb.mp3') else 64)
# fetch the whole file up to t1 (MP3 frames decode cleanly from the start; bitrate may vary, so take a margin)
b1 = int((a.t1 + 20) * kb * 125 * 1.1)
r = subprocess.run(['curl', '-s', '-m', '300', '-r', f'0-{b1}', u + '?tunnel=1'], capture_output=True)
raw = r.stdout
if len(raw) < 200000 and u.endswith('_128kb.mp3'):
    u = u.replace('_128kb.mp3', '_64kb.mp3'); kb = 64; b1 = int((a.t1 + 20) * kb * 125 * 1.1)
    raw = subprocess.run(['curl', '-s', '-m', '300', '-r', f'0-{b1}', u + '?tunnel=1'], capture_output=True).stdout
src_sha = hashlib.sha256(raw).hexdigest()
SR = 24000
pcm = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', 'pipe:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=raw, capture_output=True).stdout
x = np.frombuffer(pcm, np.float32).astype(np.float64)
dur_avail = len(x) / SR
t1 = min(a.t1, dur_avail - 1)
seg = x[int(a.t0 * SR):int(t1 * SR)]
snd = parselmouth.Sound(seg, SR)
pitch = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
f0 = pitch.selected_array['frequency']
tt = pitch.xs()
fr = int(0.01 * SR)
nfr = len(seg) // fr
en = 10 * np.log10(np.mean(seg[:nfr * fr].reshape(nfr, fr) ** 2, axis=1) + 1e-12)
thr = np.percentile(en, 95) - 35
sil = en < thr
# pause points: centres of silent runs >= 0.2 s
pauses = []
i = 0
while i < nfr:
    if sil[i]:
        j = i
        while j < nfr and sil[j]: j += 1
        if j - i >= 20: pauses.append(((i + j) / 2 * 0.01, (j - i) * 0.01))
        i = j
    else:
        i += 1
v = f0[f0 > 0]
med = float(np.median(v)) if len(v) else 200.0
best = None
cands = []
for pi, (ps, _) in enumerate(pauses):
    for pe, _ in pauses[pi + 1:]:
        L = pe - ps
        if L < (a.len or 22) - 0.01: continue
        if L > (a.len or 26) + (4 if a.len else 0): break
        m = (tt >= ps) & (tt < pe)
        ff = f0[m]; vv = ff[ff > 0]
        if len(vv) < 300: break
        k0, k1 = int(ps / 0.01), int(pe / 0.01)
        s = sil[k0:k1]
        # longest internal pause
        runs, c = [], 0
        for b in s:
            c = c + 1 if b else 0; runs.append(c)
        longest = max(runs) * 0.01 if runs else 0
        st = 12 * np.log2(vv / med)
        low = float(np.mean(vv < 0.72 * med))
        high = float(np.mean(vv > 1.9 * med))
        sc = float(np.std(st)) + 2.0 * len(vv) / (L / 0.01) - (3 if longest > 1.3 else 0) - 8 * max(0, low - 0.05) - 8 * max(0, high - 0.05)
        cands.append((sc, ps, pe, float(np.std(st)), longest, low, high))
        break
if a.at is not None:
    L = a.len or 24
    m = (tt >= a.at - a.t0) & (tt < a.at - a.t0 + L)
    cands = [(0, a.at - a.t0, a.at - a.t0 + L, 0, 0, 0, 0)]
cands.sort(reverse=True)
sc, ps, pe, sd, longest, low, high = cands[0]
cut = seg[int(ps * SR):int(pe * SR)]
fade = int(0.02 * SR)
cut[:fade] *= np.linspace(0, 1, fade); cut[-fade:] *= np.linspace(1, 0, fade)
raw16 = (np.clip(cut, -1, 1) * 32767).astype('<i2').tobytes()
# two-pass loudnorm to -18 LUFS
p1 = subprocess.run(['ffmpeg', '-hide_banner', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', '-af',
                     'loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], input=raw16, capture_output=True).stderr.decode()
js = json.loads(p1[p1.rfind('{'):p1.rfind('}') + 1])
af = (f"loudnorm=I=-18:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample={SR}")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', 'pipe:0', '-af', af, '-ar', str(SR),
                '-ac', '1', '-c:a', 'pcm_s16le', a.out], input=raw16, check=True)
p2 = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True).stderr.decode()
I = [l for l in p2.splitlines() if l.strip().startswith('I:')]
print(json.dumps({'url': u, 'source_bytes_fetched': len(raw), 'source_range_sha256': src_sha, 'cut_start_s': round(a.t0 + ps, 2),
                  'cut_end_s': round(a.t0 + pe, 2), 'dur_s': round(pe - ps, 2), 'f0_median_section': round(med, 1),
                  'f0_sd_st': round(sd, 2), 'longest_pause_s': round(longest, 2), 'low_share': round(low, 3), 'high_share': round(high, 3),
                  'n_windows': len(cands), 'loudness': I[-1].strip() if I else None,
                  'out': a.out, 'out_sha256': hashlib.sha256(open(a.out, 'rb').read()).hexdigest()}))
