"""voice11 VERIFY: decode the packed MP3s (A, B, C), split them into the 10 lines using the pack layout
(10 judged line files joined with 0.6 s digital silence), check each split against the judged 24 kHz line file
(correlation after resampling and the pack gain), write per-line 16 kHz and 44.1 kHz WAVs, the two halves and the full file.
A, B: voice11 pack_report; C: voice10 pack_report (the v11 C file is a stream copy of the round-10 C MP3).
Usage: python -I split11.py"""
import json, subprocess, hashlib
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V11 = f'{S}/voice11'
OUT = f'{V11}/verify_gates/work'
r11 = json.load(open(f'{V11}/pack_work/pack_report.json'))
r10 = json.load(open(f'{S}/voice10/pack_work/pack_report.json'))
local_sha = json.load(open(f'{V11}/judge/res/local_sha.json'))
PICKS = {'A': ('Taylor_v11_A_did_not_pass.mp3', r11['files']['Taylor_v11_A_did_not_pass.mp3']),
         'B': ('Taylor_v11_B_did_not_pass.mp3', r11['files']['Taylor_v11_B_did_not_pass.mp3']),
         'C': ('Taylor_v11_C_did_not_pass.mp3', r10['files']['Taylor_him_C_did_not_pass.mp3'])}


def dec(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


res = {}
for L, (fn, info) in PICKS.items():
    x = dec(f'{V11}/listen/{fn}', 44100)
    gain = 10 ** (info['gain_db'] / 20)
    lines, judged = [], []
    for it in info['inputs_in_order']:
        y, sr = sf.read(it['file'], dtype='float64')
        assert sr == 24000
        lines.append(y)
        judged.append(local_sha.get(it['file']) == sha(it['file']))
    y0 = resample_poly(lines[0], 147, 80) * gain
    seg = x[:len(y0) + 4410]
    off = max(range(0, 4410), key=lambda o: float(np.dot(seg[o:o + len(y0)], y0)) if o + len(y0) <= len(seg) else -1e9)
    out = {'file': fn, 'decoded_s': round(len(x) / 44100, 3), 'start_offset_samples': off,
           'all_inputs_are_judged_files_sha': all(judged), 'inputs': [it['file'] for it in info['inputs_in_order']], 'lines': []}
    pos24, gap24 = 0, int(round(0.6 * 24000))
    for i, y in enumerate(lines):
        s = off + int(round(pos24 * 44100 / 24000))
        yr = resample_poly(y, 147, 80) * gain
        e = s + len(yr)
        xs = x[s:e]
        n = min(len(xs), len(yr))
        c = float(np.corrcoef(xs[:n], yr[:n])[0, 1])
        gap = x[e + 220:e + int(0.6 * 44100) - 220] if i < 9 else x[e + 220:]
        out['lines'].append({'line': i + 1, 'start_s': round(s / 44100, 3), 'dur_s': round(n / 44100, 3),
                             'corr_with_judged_line': round(c, 5),
                             'gap_after_rms_db': round(db(gap), 1) if len(gap) else None,
                             'line_rms_db': round(db(xs), 1),
                             'peak_dbfs': round(20 * np.log10(np.max(np.abs(xs)) + 1e-12), 2)})
        sf.write(f'{OUT}/{L}_l{i + 1:02d}_44k.wav', xs.astype(np.float32), 44100, subtype='PCM_16')
        sf.write(f'{OUT}/{L}_l{i + 1:02d}_16k.wav', resample_poly(xs, 160, 441).astype(np.float32), 16000, subtype='PCM_16')
        pos24 += len(y) + gap24
    l1, l5, l6, l10 = out['lines'][0], out['lines'][4], out['lines'][5], out['lines'][9]
    h1 = x[int(l1['start_s'] * 44100):int((l5['start_s'] + l5['dur_s']) * 44100)]
    h2 = x[int(l6['start_s'] * 44100):int((l10['start_s'] + l10['dur_s']) * 44100)]
    sf.write(f'{OUT}/{L}_h1_44k.wav', h1.astype(np.float32), 44100, subtype='PCM_16')
    sf.write(f'{OUT}/{L}_h2_44k.wav', h2.astype(np.float32), 44100, subtype='PCM_16')
    sf.write(f'{OUT}/{L}_full_44k.wav', x.astype(np.float32), 44100, subtype='PCM_16')
    out['lead_in_s'] = round(l1['start_s'], 3)
    out['tail_after_last_line_s'] = round(len(x) / 44100 - (l10['start_s'] + l10['dur_s']), 3)
    out['lead_in_rms_db'] = round(db(x[:max(1, int(l1['start_s'] * 44100) - 220)]), 1)
    res[L] = out
    print(L, fn, 'offset', off, 'decoded', out['decoded_s'], 'judged-sha', out['all_inputs_are_judged_files_sha'],
          'corr min', min(l['corr_with_judged_line'] for l in out['lines']),
          'gap rms max', max(l['gap_after_rms_db'] for l in out['lines'] if l['gap_after_rms_db'] is not None),
          'tail', out['tail_after_last_line_s'], flush=True)
json.dump(res, open(f'{OUT}/split.json', 'w'), indent=1)
print('SPLIT-DONE')
