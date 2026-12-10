"""Stage C (GPU, help venv): cut the selected chunks from the 24 kHz source, high-pass 60 Hz, loudness-normalise,
write 16-bit wavs; then verify each cut: whole-clip ECAPA vs her / host centroids, and a fresh Whisper transcript.
Usage: run9.sh help tools/export_c.py <work dir> <selection.json> <centroids.npz> <out data dir>"""
import hashlib, json, os, re, sys
import numpy as np, soundfile as sf, torch
from scipy.signal import butter, sosfiltfilt
import pyloudnorm as pyln

W, SEL, CEN, D = sys.argv[1:5]
os.makedirs(f'{D}/wavs', exist_ok=True)
sel = json.load(open(SEL))
x24, sr = sf.read(f'{W}/src24.wav', dtype='float64')
x16, sr16 = sf.read(f'{W}/src16.wav', dtype='float32')
sos = butter(4, 60, 'highpass', fs=sr, output='sos')
y = sosfiltfilt(sos, x24)
meter = pyln.Meter(sr)
TARGET = -20.0
src_sha = hashlib.sha256(open(f'{W}/../src/src.mp3', 'rb').read()).hexdigest()
rows = []
for c in sel['chunks']:
    a, b = int(round(c['start'] * sr)), int(round(c['end'] * sr))
    seg = y[a:b].copy()
    f = int(0.01 * sr); ramp = np.linspace(0, 1, f)
    seg[:f] *= ramp; seg[-f:] *= ramp[::-1]
    lin = meter.integrated_loudness(seg)
    seg = seg * 10 ** ((TARGET - lin) / 20)
    pk = np.abs(seg).max()
    if pk > 10 ** (-1 / 20):
        seg *= 10 ** (-1 / 20) / pk
    path = f"{D}/wavs/{c['id']}.wav"
    sf.write(path, seg.astype(np.float32), sr, subtype='PCM_16')
    rows.append({'id': c['id'], 'file': f"wavs/{c['id']}.wav", 'source_start_s': c['start'], 'source_end_s': c['end'],
                 'dur_s': round((b - a) / sr, 3), 'text_asr_context': c['text'], 'lufs_in': round(lin, 1),
                 'lufs_out': round(meter.integrated_loudness(seg), 1), 'peak_dbfs': round(20 * np.log10(np.abs(seg).max()), 2),
                 'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest()})
print('cut', len(rows), flush=True)

# --- verify: whole-clip ECAPA on the 16 kHz source span
from speechbrain.inference.speaker import EncoderClassifier
enc = EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/root/tl/hf/sb_ecapa', run_opts={'device': 'cuda'})
cz = np.load(CEN); cA, cC, cK = cz['A'], cz['C'], cz['K']
for r in rows:
    a, b = int(r['source_start_s'] * sr16), int(r['source_end_s'] * sr16)
    with torch.no_grad():
        e = enc.encode_batch(torch.from_numpy(x16[a:b])[None].cuda()).squeeze().float().cpu().numpy()
    e /= np.linalg.norm(e)
    r['ecapa_her'] = round(float(e @ cA), 3); r['ecapa_cohost_f'] = round(float(e @ cC), 3); r['ecapa_host_m'] = round(float(e @ cK), 3)
del enc; torch.cuda.empty_cache()

# --- verify: fresh transcript of the exported clip
from faster_whisper import WhisperModel
import jiwer
m = WhisperModel('large-v3', device='cuda', compute_type='float16')
def norm(t):
    t = t.lower().replace('’', "'")
    t = re.sub(r"[^a-z0-9' ]+", ' ', t)
    return re.sub(r'\s+', ' ', t).strip()
for r in rows:
    segs, _ = m.transcribe(f"{D}/{r['file']}", language='en', beam_size=5, condition_on_previous_text=False)
    segs = list(segs)
    t = ' '.join(s.text.strip() for s in segs).strip()
    r['text'] = t
    r['wer_vs_context'] = round(jiwer.wer(norm(r['text_asr_context']) or 'x', norm(t) or 'x'), 3)
    r['asr_logprob'] = round(float(np.mean([s.avg_logprob for s in segs])) if segs else -9, 3)
    r['source_mp3_sha256'] = src_sha
with open(f'{D}/manifest_all.jsonl', 'w') as fo:
    for r in rows:
        fo.write(json.dumps(r) + '\n')
print('EXPORT-DONE', len(rows), 'minutes', round(sum(r['dur_s'] for r in rows) / 60, 2), flush=True)
