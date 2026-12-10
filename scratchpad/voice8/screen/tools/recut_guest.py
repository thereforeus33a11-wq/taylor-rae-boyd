"""Re-cut a guest-only sample from a podcast where the finder's sample carried a brief second voice.
Rules: a candidate stretch (5-11 s) must have no 'low voice' run (voiced F0 < 145 Hz for >= 0.15 s, i.e. the male
hosts, median 115 Hz) inside it or within 0.6 s of it, every 1.5 s CAM++ window must be closer to the guest centroid
than to the host centroid by >= 0.15, and it must start/end in a pause. Picks 3 stretches from different parts of the
interview, preferring wider F0 movement. Output: 24 kHz mono, 0.3 s gaps, two-pass loudnorm I=-18 LUFS TP=-1.5 dB
(the finder's method). Usage: python -I recut_guest.py src.mp3 out.wav out.json"""
import sys, json, subprocess, hashlib
import numpy as np, parselmouth, sherpa_onnx

M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_acting/models/wespeaker_en_voxceleb_CAM++.onnx'
SR = 16000
src, outw, outj = sys.argv[1:4]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
dur = len(x) / SR
p = parselmouth.Sound(x, SR).to_pitch_ac(time_step=0.05, pitch_floor=70, pitch_ceiling=500)
f0 = p.selected_array['frequency']; t = p.xs()
low = (f0 > 0) & (f0 < 145)
lowrun = np.zeros_like(low)
for i in range(len(low) - 2):
    if low[i] and low[i + 1] and low[i + 2]: lowrun[i:i + 3] = True
lowt = t[lowrun]
hop = int(0.05 * SR)
rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
thr = np.percentile(rms, 95) * 10 ** (-35 / 20)
quiet = rms < thr  # pause frames
ext = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=M, num_threads=2))
def emb(y):
    s = ext.create_stream(); s.accept_waveform(SR, y.astype(np.float32)); s.input_finished(); e = np.array(ext.compute(s)); return e / np.linalg.norm(e)
host = emb(x[int(5 * SR):int(40 * SR)])
# guest centroid from long female-F0 stretches in the middle of the episode
fem = (f0 > 160)
gseg = [x[int(a * SR):int((a + 3) * SR)] for a in np.arange(300, dur - 300, 60) if fem[(t > a) & (t < a + 3)].mean() > 0.5]
guest = emb(np.concatenate(gseg))
# candidate stretches: pause-bounded, 5-11 s
pf = np.where(quiet)[0] * 0.05
cands = []
for a in pf[::4]:
    for L in (11, 10, 9, 8, 7, 6, 5):
        b = a + L
        if b >= dur - 1: continue
        endp = pf[(pf > b - 0.3) & (pf < b + 0.3)]
        if not len(endp): continue
        b = float(endp[0])
        if np.any((lowt > a - 0.6) & (lowt < b + 0.6)): continue
        y = x[int(a * SR):int(b * SR)]
        ws = [emb(y[i:i + int(1.5 * SR)]) for i in range(0, len(y) - int(1.5 * SR) + 1, int(0.5 * SR))]
        ws = [w for w in ws]
        dg = min(float(w @ guest) - float(w @ host) for w in ws)
        if dg < 0.15: continue
        ff = f0[(t > a) & (t < b) & (f0 > 0)]
        if len(ff) < 40: continue
        rng = float(np.percentile(12 * np.log2(ff), 95) - np.percentile(12 * np.log2(ff), 5))
        cands.append({'start': round(float(a), 2), 'end': round(b, 2), 'dur': round(float(b - a), 2), 'f0_med': round(float(np.median(ff)), 1),
                      'f0_range_st': round(rng, 1), 'min_guest_minus_host_cos': round(dg, 3)})
        break
print('candidates', len(cands))
# pick stretches >= 6 s, at least 60 s apart, widest F0 movement first, until about 24 s in total (max 4)
pick = []
import os
EXCL = [float(v) for v in os.environ.get('EXCLUDE_STARTS', '').split(',') if v]  # stretches to skip (e.g. a self-introduction with her name)
for c in sorted([c for c in cands if c['dur'] >= 6 and not any(abs(c['start'] - e) < 15 for e in EXCL)], key=lambda c: -c['f0_range_st']):
    if all(abs(c['start'] - q['start']) >= 60 for q in pick):
        pick.append(c)
    if sum(q['dur'] for q in pick) >= 24 or len(pick) == 4: break
pick.sort(key=lambda c: c['start'])
print(pick)
tmp = outw + '.tmp.wav'
# concatenate with 0.3 s silence gaps
inputs = []
for i, c in enumerate(pick):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(c['start']), '-t', str(c['dur']), '-i', src, '-ac', '1', '-ar', '24000',
                    '-af', f"afade=t=in:d=0.01,afade=t=out:st={c['dur'] - 0.01}:d=0.01", f'{outw}.p{i}.wav'], check=True)
    inputs.append(f'{outw}.p{i}.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-t', '0.3', '-i', 'anullsrc=r=24000:cl=mono', f'{outw}.gap.wav'], check=True)
lst = outw + '.list.txt'
with open(lst, 'w') as fh:
    for i, w in enumerate(inputs):
        fh.write(f"file '{w}'\n")
        if i < len(inputs) - 1: fh.write(f"file '{outw}.gap.wav'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:a', 'pcm_s16le', tmp], check=True)
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', tmp, '-af', 'loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
af = (f"loudnorm=I=-18:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', '24000', '-ac', '1', '-c:a', 'pcm_s16le', outw], check=True)
import os
for w in inputs + [f'{outw}.gap.wav', lst, tmp]: os.remove(w)
sha = hashlib.sha256(open(outw, 'rb').read()).hexdigest()
src_sha = hashlib.sha256(open(src, 'rb').read()).hexdigest()
json.dump({'source': src, 'source_sha256': src_sha, 'segments': pick, 'method': __doc__, 'out': outw, 'out_sha256': sha,
           'host_guest_cos': round(float(host @ guest), 3), 'n_candidates': len(cands)}, open(outj, 'w'), indent=1)
print('wrote', outw, sha)
