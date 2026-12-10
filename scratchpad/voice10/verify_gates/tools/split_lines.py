"""voice10 VERIFY gates: decode the packed MP3s, split them into the 10 lines using the pack layout
(10 line files joined with 0.6 s digital silence), check each split against the judged 24 kHz line file
(correlation after resampling and the pack gain), write per-line 16 kHz and 44.1 kHz WAVs and the two halves.
Usage: python -I split_lines.py  (paths fixed below)"""
import json, os, subprocess, sys, hashlib
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

V10 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10'
OUT = f'{V10}/verify_gates/work'
rep = json.load(open(f'{V10}/pack_work/pack_report.json'))
PICKS = {'A': 'Taylor_him_A_did_not_pass.mp3', 'B': 'Taylor_him_B_did_not_pass.mp3', 'C': 'Taylor_him_C_did_not_pass.mp3'}


def dec(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


res = {}
for L, fn in PICKS.items():
    info = rep['files'][fn]
    x = dec(f'{V10}/listen/{fn}', 44100)
    durs = [i['dur_s'] for i in info['inputs_in_order']]
    gain = 10 ** (info['gain_db'] / 20)
    # expected layout in 24 kHz samples
    n24 = [int(round(d * 24000)) for d in durs]
    gap24 = int(round(0.6 * 24000))
    # find global offset by correlating the first judged line (resampled) with the decoded start
    lines = []
    for i, it in enumerate(info['inputs_in_order']):
        y, sr = sf.read(it['file'], dtype='float64')
        assert sr == 24000
        lines.append(y)
    y0 = resample_poly(lines[0], 147, 80) * gain
    seg = x[:len(y0) + 4410]
    best = max(range(0, 4410), key=lambda o: float(np.dot(seg[o:o + len(y0)], y0)) if o + len(y0) <= len(seg) else -1e9)
    off = best
    out = {'file': fn, 'decoded_s': round(len(x) / 44100, 3), 'start_offset_samples': off, 'lines': []}
    pos24 = 0
    for i, y in enumerate(lines):
        s = off + int(round(pos24 * 44100 / 24000))
        yr = resample_poly(y, 147, 80) * gain
        e = s + len(yr)
        xs = x[s:e]
        n = min(len(xs), len(yr))
        c = float(np.corrcoef(xs[:n], yr[:n])[0, 1])
        gap = x[e + 220:e + int(0.6 * 44100) - 220] if i < 9 else x[e + 220:]
        out['lines'].append({'line': i + 1, 'start_s': round(s / 44100, 3), 'dur_s': round(n / 44100, 3),
                             'corr_with_judged_line': round(c, 5), 'gap_after_rms_db': round(db(gap), 1) if len(gap) else None,
                             'line_rms_db': round(db(xs), 1),
                             'peak_dbfs': round(20 * np.log10(np.max(np.abs(xs)) + 1e-12), 2)})
        sf.write(f'{OUT}/{L}_l{i + 1:02d}_44k.wav', xs.astype(np.float32), 44100, subtype='PCM_16')
        x16 = resample_poly(xs, 160, 441)
        sf.write(f'{OUT}/{L}_l{i + 1:02d}_16k.wav', x16.astype(np.float32), 16000, subtype='PCM_16')
        pos24 += len(y) + gap24
    # halves (lines 1-5, 6-10) and full, cut from the decoded MP3 (0.6 s gaps kept)
    l1 = out['lines'][0]; l5 = out['lines'][4]; l6 = out['lines'][5]; l10 = out['lines'][9]
    h1 = x[int(l1['start_s'] * 44100):int((l5['start_s'] + l5['dur_s']) * 44100)]
    h2 = x[int(l6['start_s'] * 44100):int((l10['start_s'] + l10['dur_s']) * 44100)]
    sf.write(f'{OUT}/{L}_h1_44k.wav', h1.astype(np.float32), 44100, subtype='PCM_16')
    sf.write(f'{OUT}/{L}_h2_44k.wav', h2.astype(np.float32), 44100, subtype='PCM_16')
    sf.write(f'{OUT}/{L}_full_44k.wav', x.astype(np.float32), 44100, subtype='PCM_16')
    out['h1_s'] = round(len(h1) / 44100, 2); out['h2_s'] = round(len(h2) / 44100, 2)
    out['tail_after_last_line_s'] = round(len(x) / 44100 - (l10['start_s'] + l10['dur_s']), 3)
    res[L] = out
    print(L, fn, 'offset', off, 'decoded', out['decoded_s'], 'corr min', min(l['corr_with_judged_line'] for l in out['lines']),
          'gap rms max', max(l['gap_after_rms_db'] for l in out['lines'] if l['gap_after_rms_db'] is not None),
          'tail', out['tail_after_last_line_s'], flush=True)
json.dump(res, open(f'{OUT}/split.json', 'w'), indent=1)
print('SPLIT-DONE')
