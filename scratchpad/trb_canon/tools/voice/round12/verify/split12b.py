"""voice12 VERIFY2 (after the gruff swap to G_noflat; copy of split12.py plus ALL_V12 gap check and meter cuts of ALL_V12): decode the packed MP3s (gruff, smooth, blend, round-11 A), split each into its 10 lines using the
pack layout (10 judged line files joined with 0.6 s digital silence), check each line against the judged 24 kHz line
file (correlation after resampling and the pack gain), check the line files are the judged ones (sha256 vs the judge's
local_sha record; for the build_nat voices also the 16-bit PCM hash vs the pod record), correlate the whole decoded MP3
with the exact judge 'full' clip, and write per-line 16 kHz and 44.1 kHz WAVs, the two halves and the full file.
Also checks ALL_V12.mp3 segments against the single MP3s at the stated timestamps.
Usage: python -I split12.py work_dir out.json"""
import json, subprocess, hashlib, sys, wave
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

import os, sys
S = os.environ.get('TAYLOR_WORK') or sys.exit('set TAYLOR_WORK to the folder that holds the voice round folders (voice11/, voice12/ ...)')
V12, V11 = f'{S}/voice12', f'{S}/voice11'
OUT, OUTJ = sys.argv[1], sys.argv[2]
r12 = json.load(open(f'{V12}/pack_work/pack_report.json'))
r11 = json.load(open(f'{V11}/pack_work/pack_report.json'))
lsha = json.load(open(f'{V12}/judge/res/local_sha.json'))
lsha_vals = set(lsha.values())
pcm_pod = dict(l.split() for l in open(f'{V12}/judge/res/pcm_pod_nat.txt') if l.strip())
unblind = json.load(open(f'{V12}/judge/unblind.json'))
full_clip = {v['subject'].split('|')[0]: k for k, v in unblind.items() if v['subject'].endswith('|full')}
PICKS = {'G': ('G_noflat', 'Taylor_v12_gruff_did_not_pass.mp3', r12['files']['Taylor_v12_gruff_did_not_pass.mp3']),
         'P': ('P_flat', 'Taylor_v12_smooth_did_not_pass.mp3', r12['files']['Taylor_v12_smooth_did_not_pass.mp3']),
         'B': ('nBf', 'Taylor_v12_blend_did_not_pass.mp3', r12['files']['Taylor_v12_blend_did_not_pass.mp3']),
         'A': ('MX6', 'Taylor_v11_A_for_comparison.mp3', r11['files']['Taylor_v11_A_did_not_pass.mp3'])}


def dec(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def pcmsha(p):
    with wave.open(p, 'rb') as w:
        return hashlib.sha256(w.readframes(w.getnframes())).hexdigest()[:16]


def bestcorr(a, b, maxlag):
    """max normalised correlation of b inside a over lags 0..maxlag"""
    from scipy.signal import correlate
    n = len(b)
    a = a[:maxlag + n]
    num = correlate(a, b, mode='valid', method='fft')
    cs = np.concatenate([[0.0], np.cumsum(a ** 2)])
    en = np.sqrt(cs[n:] - cs[:-n] + 1e-12)
    c = num / (en * np.linalg.norm(b) + 1e-12)
    o = int(np.argmax(c))
    return float(c[o]), o


res = {}
decoded = {}
for L, (vid, fn, info) in PICKS.items():
    x = dec(f'{V12}/listen/{fn}', 44100)
    decoded[L] = x
    gain = 10 ** (info['gain_db'] / 20)
    lines, judged, pcm_ok = [], [], []
    for it in info['inputs_in_order']:
        y, sr = sf.read(it['file'], dtype='float64')
        assert sr == 24000
        lines.append(y)
        judged.append(sha(it['file']) in lsha_vals)
        if '/build_nat/' in it['file']:
            key = it['file'].split('/build_nat/')[1].replace('.wav', '')
            pcm_ok.append(pcmsha(it['file']) == pcm_pod.get(key))
    y0 = resample_poly(lines[0], 147, 80) * gain
    seg = x[:len(y0) + 4410]
    off = max(range(0, 4410), key=lambda o: float(np.dot(seg[o:o + len(y0)], y0)) if o + len(y0) <= len(seg) else -1e9)
    out = {'id': vid, 'file': fn, 'decoded_s': round(len(x) / 44100, 3), 'start_offset_samples': off,
           'all_inputs_sha_in_judge_record': all(judged), 'n_inputs': len(judged),
           'build_nat_pcm_equal_to_pod_record': (all(pcm_ok) if pcm_ok else None), 'n_pcm_checked': len(pcm_ok),
           'inputs': [it['file'].split('/scratchpad/')[1] for it in info['inputs_in_order']], 'lines': []}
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
                             'judged_dur_s': round(len(y) / 24000, 3),
                             'corr_with_judged_line': round(c, 5),
                             'gap_after_rms_db': round(db(gap), 1) if len(gap) else None,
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
    # whole-file correlation with the exact judge 'full' clip (what the judges' meter heard)
    jc = f'{V12}/judge/clips/{full_clip[vid]}.wav'
    jx = dec(jc, 44100)
    a, b = (x, jx) if len(x) >= len(jx) else (jx, x)
    core = b[int(0.5 * 44100):int(0.5 * 44100) + int(20 * 44100)]
    c0, o0 = bestcorr(a, core, int(3 * 44100))
    lag = o0 - int(0.5 * 44100)
    n = min(len(a) - max(0, lag), len(b))
    cc = float(np.corrcoef(a[max(0, lag):max(0, lag) + n], b[:n])[0, 1]) if lag >= 0 else None
    out['judge_full_clip'] = {'clip': full_clip[vid], 'clip_s': round(len(jx) / 44100, 3), 'lag_s': round(lag / 44100, 4),
                              'corr_whole': round(cc, 5) if cc is not None else None}
    out['lead_in_s'] = round(l1['start_s'], 3)
    out['tail_after_last_line_s'] = round(len(x) / 44100 - (l10['start_s'] + l10['dur_s']), 3)
    out['min_line_corr'] = min(l['corr_with_judged_line'] for l in out['lines'])
    res[L] = out
    print(L, vid, fn, 'decoded', out['decoded_s'], 'sha-judged', out['all_inputs_sha_in_judge_record'], 'pcm', out['build_nat_pcm_equal_to_pod_record'],
          'line corr min', out['min_line_corr'], 'judge clip corr', out['judge_full_clip'], flush=True)

# ALL_V12: each voice at its stated start should equal the single MP3 (same pre-encode audio, different bitrate)
allx = dec(f'{V12}/listen/ALL_V12.mp3', 44100)
ts = r12['files']['ALL_V12.mp3']['timestamps']
order = ['G', 'P', 'B', 'A']
res['ALL_V12'] = {'decoded_s': round(len(allx) / 44100, 3), 'segments': []}
for L, t in zip(order, ts):
    x = decoded[L]
    first = res[L]['lines'][0]['start_s']
    core = x[int(first * 44100):int(first * 44100) + int(15 * 44100)]
    s_guess = int((t['start_s'] - 1.0) * 44100)
    c, o = bestcorr(allx[s_guess:], core, int(2.5 * 44100))
    voice_start = (s_guess + o) / 44100 - 0 + 0  # where line 1 of this voice begins in ALL
    lag_file = (s_guess + o) / 44100 - first      # where the single file's t=0 maps in ALL
    n = len(x)
    st = int(round(lag_file * 44100))
    seg = allx[st:st + n]
    m = min(len(seg), n)
    cc = float(np.corrcoef(seg[:m], x[:m])[0, 1])
    gain_db = round(db(seg[:m]) - db(x[:m]), 2)
    res['ALL_V12']['segments'].append({'voice': L, 'label': t['label'], 'stated_start_s': t['start_s'], 'stated_end_s': t['end_s'],
                                       'found_line1_s': round(voice_start, 3), 'found_minus_stated_s': round(voice_start - t['start_s'], 3),
                                       'found_end_s': round(lag_file + res[L]['lines'][9]['start_s'] + res[L]['lines'][9]['dur_s'], 3),
                                       'corr_with_single_mp3': round(cc, 5), 'level_vs_single_db': gain_db, 'file_t0_in_all_samples': st})
    print('ALL', L, res['ALL_V12']['segments'][-1], flush=True)
# --- VERIFY2 additions -------------------------------------------------------------------------------------------
# (a) cuts of each voice inside ALL_V12 for the youth meter (same line positions as the single file)
# (b) everything outside the four voice spans must be chime or silence
from scipy.signal import welch
spans = []
for L, sg in zip(order, res['ALL_V12']['segments']):
    st = sg['file_t0_in_all_samples']
    seg = allx[st:st + len(decoded[L])]
    ln = res[L]['lines']
    sf.write(f'{OUT}/ALL{L}_full_44k.wav', seg[int(ln[0]['start_s'] * 44100):int((ln[9]['start_s'] + ln[9]['dur_s']) * 44100)].astype(np.float32), 44100, subtype='PCM_16')
    sf.write(f'{OUT}/ALL{L}_h1_44k.wav', seg[int(ln[0]['start_s'] * 44100):int((ln[4]['start_s'] + ln[4]['dur_s']) * 44100)].astype(np.float32), 44100, subtype='PCM_16')
    sf.write(f'{OUT}/ALL{L}_h2_44k.wav', seg[int(ln[5]['start_s'] * 44100):int((ln[9]['start_s'] + ln[9]['dur_s']) * 44100)].astype(np.float32), 44100, subtype='PCM_16')
    for i, l in enumerate(ln):
        a = int(round(l['start_s'] * 44100)); sf.write(f'{OUT}/ALL{L}_l{i + 1:02d}_44k.wav', seg[a:a + int(round(l['dur_s'] * 44100))].astype(np.float32), 44100, subtype='PCM_16')
    spans.append((st + int(ln[0]['start_s'] * 44100), st + int((ln[9]['start_s'] + ln[9]['dur_s']) * 44100)))
sf.write(f'{OUT}/ALL_full_44k.wav', allx.astype(np.float32), 44100, subtype='PCM_16')
gaps = []
edges = [0] + [e for s_, e in spans]
starts_ = [s_ for s_, e in spans] + [len(allx)]
for k, (g0, g1) in enumerate(zip(edges, starts_)):
    g0e, g1e = g0 + (int(0.02 * 44100) if k else 0), g1 - int(0.02 * 44100)
    x = allx[g0e:g1e]
    fr = x[:len(x) // 882 * 882].reshape(-1, 882)
    rdb = 20 * np.log10(np.sqrt(np.mean(fr ** 2, axis=1)) + 1e-12)
    loud = np.where(rdb > -60)[0]
    info = {'from_s': round(g0 / 44100, 3), 'to_s': round(g1 / 44100, 3), 'max_frame_rms_db': round(float(rdb.max()), 1) if len(rdb) else None,
            'loud_s': round(len(loud) * 0.02, 2)}
    if len(loud):
        a, b = loud[0] * 882, (loud[-1] + 1) * 882
        info['loud_from_s'] = round((g0e + a) / 44100, 3); info['loud_to_s'] = round((g0e + b) / 44100, 3)
        y = x[a:b]
        f, P = welch(y, 44100, nperseg=4096)
        tone = P[((f > 764) & (f < 804)) | ((f > 1155) & (f < 1195))].sum() / P.sum()
        info['chime_tone_energy_share'] = round(float(tone), 4)
        q = np.concatenate([x[:a], x[b:]])
        info['rest_max_abs'] = round(float(np.max(np.abs(q))), 6) if len(q) else 0.0
    gaps.append(info)
res['ALL_V12']['between_voices'] = gaps
print('GAPS', json.dumps(gaps), flush=True)
json.dump(res, open(OUTJ, 'w'), indent=1)
print('SPLIT-DONE', flush=True)
