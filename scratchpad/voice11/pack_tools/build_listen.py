"""Build the round-11 listening pack in voice11/listen/ (run with the find_acting venv python, -I).

No variant passed every gate this round, so the judge's three closest misses are packed, each labelled "did not pass":
  Taylor_v11_A_did_not_pass.mp3 = MX6, B = MX8 (both new this round, built from the judged 24 kHz line files),
  C = round 10's C (shift_post7f86): its round-10 MP3 audio is reused unchanged; only the file name and tags change
  (stream copy, no re-encode; checked by decoding both and comparing every sample).
A and B: the 10 judged line files (24 kHz) in order with 0.6 s gaps -> soxr to 44.1 kHz -> ONE gain to -18 LUFS ->
peak guard only if the true peak would pass -1 dBTP (lookahead limiter, auto-level off) -> MP3 192 kb/s CBR mono 44.1 kHz.
Starting_point_Voice02.mp3: byte copy of the round-10 pack file.
ALL_V11.mp3 (128 kb/s mono): [1.0 s quiet][chime][0.5 s quiet][voice] for: starting point, A, B, C; 1.0 s quiet at end.
Then verifies every MP3: full decode, duration, codec/rate/channels/bitrate, loudness, true peak, voiced share,
longest quiet run, size under 7 MB, and a match against its own pre-encode audio.
"""
import datetime, hashlib, json, os, shutil, subprocess
import numpy as np
import soundfile as sf

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice11'
V10L = f'{S}/voice10/listen'
OUT = f'{V}/listen'
WORK = f'{V}/pack_work'
LOCAL_SHA = f'{V}/judge/res/local_sha.json'
VOICE02_SHA = 'a4b7cf73b3dfd811dc19c368228305ce764600db1c35a0fd01713ac5041f82b6'
R10C_SHA = '955b899308c452ae4d21b5bb42cd4c1ab468b89c7ef89919e795c8d061e63d27'
SR = 44100
TARGET = -18.0
TP_MAX = -1.0
GAP = 0.6
MAX_BYTES = 7 * 1024 * 1024
ALBUM = 'Taylor voice round 11'
os.makedirs(OUT, exist_ok=True)
os.makedirs(WORK, exist_ok=True)

LABEL = {
    'A': 'Taylor v11 A (did not pass): most natural, bets split man and woman, but every listener was sure',
    'B': 'Taylor v11 B (did not pass): lowest new voice and a little gruffer, but heard as synthetic',
    'C': "Taylor v11 C (did not pass): round 10's C, most Southern, mostly heard as a woman",
}
BUILD = [  # letter, internal id, judged dir, line files in order
    ('A', 'MX6', f'{V}/build_mix/MX6', [f'l{i}.wav' for i in range(10)]),
    ('B', 'MX8', f'{V}/build_mix/MX8', [f'l{i}.wav' for i in range(10)]),
]
R10C_LINES = (f'{S}/voice10/build_shift/shift_post7f86', [f'l{i:02d}.wav' for i in range(1, 11)])


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(' '.join(cmd) + '\n' + r.stderr[-2000:])
    return r


def ebur128(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true+sample',
                        '-f', 'null', '-'], capture_output=True, text=True)
    out, sec = {}, None
    for line in r.stderr.splitlines():
        s = line.strip()
        if s.startswith('Integrated loudness'): sec = 'I'
        elif s.startswith('Loudness range'): sec = 'LRA'
        elif s.startswith('Sample peak'): sec = 'SP'
        elif s.startswith('True peak'): sec = 'TP'
        elif s.startswith('I:') and sec == 'I': out['lufs_i'] = float(s.split()[1])
        elif s.startswith('LRA:') and sec == 'LRA': out['lra_lu'] = float(s.split()[1])
        elif s.startswith('Peak:') and sec in ('SP', 'TP'):
            out['sample_peak_dbfs' if sec == 'SP' else 'true_peak_dbtp'] = float(s.split()[1])
    return out


def probe(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries',
             'format=duration,bit_rate:stream=codec_name,sample_rate,channels,bit_rate', '-of', 'json', path])
    j = json.loads(r.stdout)
    return float(j['format']['duration']), j['streams'][0]


def decode(path, resample=True):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1']
    if resample:
        cmd += ['-ar', str(SR), '-af', 'aresample=resampler=soxr:precision=28']
    r = subprocess.run(cmd + ['-'], capture_output=True)
    if r.returncode != 0 or r.stderr.strip():
        raise RuntimeError('decode problem %s: %s' % (path, r.stderr.decode()[-500:]))
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def frame_db(x, win=0.1):
    n = int(SR * win); k = len(x) // n
    return 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(axis=1)) + 1e-12)


def voiced_share(x):
    return float((frame_db(x) > -45.0).mean())


def longest_quiet(x):
    best = cur = 0
    for v in frame_db(x):
        cur = cur + 1 if v < -55.0 else 0
        best = max(best, cur)
    return round(best * 0.1, 2)


def best_corr(a, b, maxlag=4000):
    n = min(len(a), len(b))
    a = a[:n].astype(np.float64); b = b[:n].astype(np.float64)
    L = 1 << int(np.ceil(np.log2(2 * n)))
    c = np.fft.irfft(np.fft.rfft(a, L) * np.conj(np.fft.rfft(b, L)), L)
    c = np.concatenate([c[-maxlag:], c[:maxlag + 1]])
    i = int(np.argmax(np.abs(c)))
    return round(float(c[i] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)), 4), i - maxlag


def chime():
    def tone(f, d):
        t = np.arange(int(SR * d)) / SR
        env = np.ones_like(t); r = int(SR * 0.008)
        ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, r))
        env[:r] = ramp; env[-r:] = ramp[::-1]
        return 0.10 * np.sin(2 * np.pi * f * t) * env
    return np.concatenate([tone(784.0, 0.11), np.zeros(int(SR * 0.04)), tone(1174.7, 0.16)]).astype(np.float32)


def fmt_ts(s):
    m = int(s // 60)
    return '%d:%04.1f' % (m, s - 60 * m)


def mp3(src_wav, dst, title, kbps=192, meta_file=None):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src_wav]
    if meta_file:
        cmd += ['-i', meta_file, '-map', '0:a', '-map_metadata', '1', '-map_chapters', '1']
    else:
        cmd += ['-metadata', f'title={title}', '-metadata', f'album={ALBUM}']
    cmd += ['-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-ac', '1', '-ar', str(SR), '-id3v2_version', '3', dst]
    run(cmd)


report = {'built_utc': None, 'target_lufs': TARGET, 'true_peak_max_dbtp': TP_MAX, 'gap_s': GAP,
          'mp3': '192 kb/s CBR, mono, 44.1 kHz, libmp3lame (ALL_V11.mp3: 128 kb/s)', 'eligible_picks': 0,
          'note': 'no variant passed all seven gates; the judge\'s three closest misses are packed and labelled did not pass',
          'files': {}}

want = json.load(open(LOCAL_SHA))
pre, expect = {}, {}

# ---------- A and B: built from the judged line files
for letter, vid, d, names in BUILD:
    lines = []
    for n, fn in enumerate(names):
        p = f'{d}/{fn}'
        h = sha256(p)
        assert want.get(p) == h, f'not the judged file: {p}'
        info = sf.info(p)
        lines.append({'line': n + 1, 'file': p, 'sha256': h, 'sr': info.samplerate, 'channels': info.channels,
                      'dur_s': round(info.frames / info.samplerate, 3)})
    parts = []
    for n, l in enumerate(lines):
        x, sr = sf.read(l['file'], dtype='float32')
        assert sr == 24000 and x.ndim == 1
        parts.append(x)
        if n < len(lines) - 1:
            parts.append(np.zeros(int(round(24000 * GAP)), dtype=np.float32))
    raw24 = np.concatenate(parts)
    mont, _ = sf.read(f'{d}/montage.wav', dtype='float32')
    same_as_montage = bool(len(mont) == len(raw24) and np.max(np.abs(mont - raw24)) < 2e-4)
    raw24_wav = f'{WORK}/{letter}_raw24k.wav'
    sf.write(raw24_wav, raw24, 24000, subtype='FLOAT')
    raw44_wav = f'{WORK}/{letter}_raw44k.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw24_wav, '-af', 'aresample=44100:resampler=soxr:precision=28',
         '-ac', '1', '-c:a', 'pcm_f32le', raw44_wav])
    m0 = ebur128(raw44_wav)
    gain = round(TARGET - m0['lufs_i'], 2)
    guard = (m0['true_peak_dbtp'] + gain) > TP_MAX
    af = f'volume={gain}dB'
    if guard:
        lim = 10 ** ((TP_MAX - 0.5) / 20)  # -1.5 dBFS ceiling, oversampled, auto-level off
        af += (f',aresample=176400:resampler=soxr,alimiter=limit={lim:.4f}:attack=1:release=60:level=disabled:latency=1,'
               'aresample=44100:resampler=soxr')
    pre_wav = f'{WORK}/Taylor_v11_{letter}_44k.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw44_wav, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre_wav])
    m1 = ebur128(pre_wav)
    gain_first, ebur_first = gain, m1['lufs_i']
    if guard and abs(m1['lufs_i'] - TARGET) > 0.15:  # the peak guard took some loudness: one correction of the single gain
        gain = round(gain + (TARGET - m1['lufs_i']), 2)
        af = f'volume={gain}dB' + af[af.index(','):]
        run(['ffmpeg', '-v', 'error', '-y', '-i', raw44_wav, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre_wav])
        m1 = ebur128(pre_wav)
    fn_mp3 = f'Taylor_v11_{letter}_did_not_pass.mp3'
    mp3(pre_wav, f'{OUT}/{fn_mp3}', LABEL[letter])
    pre[letter] = pre_wav
    expect[fn_mp3] = (pre_wav, sum(l['dur_s'] for l in lines) + 9 * GAP, True, 192000)
    report['files'][fn_mp3] = {
        'what': LABEL[letter] + ' (internal id %s); his 10 test lines in order' % vid,
        'internal_id': vid, 'passed_all_gates': False,
        'inputs_in_order': lines, 'same_samples_as_judged_montage': same_as_montage,
        'steps': ['concatenate the 10 judged line files with 0.6 s digital silence between lines (24 kHz)',
                  'resample 24 kHz -> 44.1 kHz (soxr, precision 28)',
                  f'one gain for the whole file: {gain:+.2f} dB (measured {m0["lufs_i"]} LUFS -> {TARGET}'
                  + (f'; first try {gain_first:+.2f} dB, corrected once because the peak guard took {round(TARGET - ebur_first, 1)} LU)'
                     if gain != gain_first else ')'),
                  ('peak guard: lookahead limiter at -1.5 dBFS, 4x oversampled, auto-level off (only samples above the ceiling are touched)'
                   if guard else 'peak guard not needed (true peak after gain stays under -1 dBTP); not applied'),
                  'MP3 192 kb/s CBR mono 44.1 kHz'],
        'gain_db': gain, 'peak_guard_applied': guard, 'measure_before': m0, 'measure_pre_encode': m1,
        'pre_encode_sha256': sha256(pre_wav)}
    os.remove(raw24_wav)
    os.remove(raw44_wav)

# ---------- C: round 10 C, same audio, new name and tags (stream copy)
src_c = f'{V10L}/Taylor_him_C_did_not_pass.mp3'
assert sha256(src_c) == R10C_SHA
for fn in R10C_LINES[1]:  # the round-11 judge heard exactly these round-10 line files
    p = f'{R10C_LINES[0]}/{fn}'
    assert want.get(p) == sha256(p), f'not the judged file: {p}'
fn_c = 'Taylor_v11_C_did_not_pass.mp3'
run(['ffmpeg', '-v', 'error', '-y', '-i', src_c, '-map', '0:a', '-c', 'copy', '-map_metadata', '-1',
     '-metadata', f'title={LABEL["C"]}', '-metadata', f'album={ALBUM}', '-id3v2_version', '3', f'{OUT}/{fn_c}'])
xa, xb = decode(src_c, resample=False), decode(f'{OUT}/{fn_c}', resample=False)
c_identical = bool(len(xa) == len(xb) and np.array_equal(xa, xb))
assert c_identical, 'relabelled C does not decode to the same samples'
expect[fn_c] = (None, 84.167, True, 192000)
report['files'][fn_c] = {
    'what': LABEL['C'] + ' (internal id r10_C = round 10 shift_post7f86); his 10 test lines in order',
    'internal_id': 'r10_C', 'passed_all_gates': False,
    'reused_from': 'round 10 pack file Taylor_him_C_did_not_pass.mp3', 'reused_sha256': R10C_SHA,
    'steps': ['stream copy of the round-10 MP3 (no decode, no re-encode); old tags removed; new title and album tags'],
    'decodes_to_identical_samples_as_round10_file': c_identical,
    'judged_line_files_sha_checked': True}

# ---------- starting point: byte copy
assert sha256(f'{V10L}/Starting_point_Voice02.mp3') == VOICE02_SHA
shutil.copy2(f'{V10L}/Starting_point_Voice02.mp3', f'{OUT}/Starting_point_Voice02.mp3')
report['files']['Starting_point_Voice02.mp3'] = {
    'what': 'byte copy of lineup Voice 02 (her own speech, the source you chose); no processing in this stage',
    'copied_from': 'round 10 pack', 'sha256': VOICE02_SHA}
expect['Starting_point_Voice02.mp3'] = (None, 25.0, True, 192000)

# ---------- combined, 128 kb/s
seq = [('Starting point (Voice 02, her own speech)', decode(f'{OUT}/Starting_point_Voice02.mp3')),
       (LABEL['A'], sf.read(pre['A'], dtype='float32')[0]),
       (LABEL['B'], sf.read(pre['B'], dtype='float32')[0]),
       (LABEL['C'], decode(f'{OUT}/{fn_c}'))]
ch = chime()
sil = lambda s: np.zeros(int(SR * s), dtype=np.float32)
pieces, ts, t = [], [], 0.0
for label, x in seq:
    pieces.append(sil(1.0)); t += 1.0
    chime_at = t
    pieces.append(ch); t += len(ch) / SR
    pieces.append(sil(0.5)); t += 0.5
    start = t
    pieces.append(x.astype(np.float32)); t += len(x) / SR
    ts.append({'label': label, 'chime_s': round(chime_at, 2), 'start_s': round(start, 2), 'end_s': round(t, 2),
               'start': fmt_ts(start), 'end': fmt_ts(t)})
pieces.append(sil(1.0)); t += 1.0
comb_wav = f'{WORK}/ALL_V11_44k.wav'
sf.write(comb_wav, np.concatenate(pieces), SR, subtype='FLOAT')
meta = f'{WORK}/chapters.ffmeta'
with open(meta, 'w') as f:
    f.write(';FFMETADATA1\ntitle=Taylor voice round 11, all voices\nalbum=%s\n'
            'comment=Each voice starts after a two-note chime. No new voice passed every check. See LISTEN.md\n' % ALBUM)
    for i, s in enumerate(ts):
        beg = int(s['chime_s'] * 1000)
        end = int((ts[i + 1]['chime_s'] if i + 1 < len(ts) else t) * 1000)
        f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n' % (beg, end, s['label']))
mp3(comb_wav, f'{OUT}/ALL_V11.mp3', None, kbps=128, meta_file=meta)
with open(f'{OUT}/ALL_V11_timestamps.txt', 'w') as f:
    f.write('ALL_V11.mp3: each voice starts right after a short two-note chime.\n'
            'Times are minutes:seconds from the start of the file.\n'
            'None of the voices (A, B, C) passed every check this round. They are here for your ear only.\n\n')
    for s in ts:
        f.write('%-100s starts %s  ends %s\n' % (s['label'], s['start'], s['end']))
    f.write('\nTotal length %s\n' % fmt_ts(t))
report['files']['ALL_V11.mp3'] = {
    'what': 'starting point, then A, B, C (all did not pass), each after a short two-note chime; 128 kb/s mono',
    'layout': '1.0 s quiet, chime (784 Hz 0.11 s, 0.04 s gap, 1175 Hz 0.16 s, -20 dBFS), 0.5 s quiet, voice; 1.0 s quiet at the end',
    'timestamps': ts, 'duration_s': round(t, 2), 'pre_encode_sha256': sha256(comb_wav),
    'parts': ['Starting_point_Voice02.mp3 decoded to 44.1 kHz (no gain change; already -18 LUFS)',
              'Taylor_v11_A and _B pre-encode WAVs (the same audio as their MP3s)',
              'Taylor_v11_C_did_not_pass.mp3 decoded to 44.1 kHz (no gain change; already -18 LUFS)']}
expect['ALL_V11.mp3'] = (comb_wav, t, False, 128000)

# ---------- verify every mp3
checks, all_ok = [], True
for fn, (ref, exp_dur, loud_check, br) in expect.items():
    p = f'{OUT}/{fn}'
    dur, st = probe(p)
    x = decode(p)
    m = ebur128(p)
    c = {'file': fn, 'bytes': os.path.getsize(p), 'sha256': sha256(p), 'duration_s': round(dur, 3),
         'expected_s': round(exp_dur, 2), 'codec': st.get('codec_name'), 'sample_rate': st.get('sample_rate'),
         'channels': st.get('channels'), 'bit_rate': st.get('bit_rate'), 'decoded_s': round(len(x) / SR, 3),
         'measure': m, 'voiced_share': round(voiced_share(x), 3), 'longest_quiet_s': longest_quiet(x),
         'peak_abs': round(float(np.abs(x).max()), 4)}
    if ref:
        r, _ = sf.read(ref, dtype='float32')
        c['corr_with_pre_encode'], c['lag_samples'] = best_corr(r, x)
    ok = (c['codec'] == 'mp3' and int(c['sample_rate']) == SR and int(c['channels']) == 1
          and abs(int(c['bit_rate']) - br) < 2000 and abs(dur - exp_dur) < 0.15
          and abs(c['decoded_s'] - dur) < 0.15 and c['bytes'] < MAX_BYTES
          and c['voiced_share'] > 0.4 and c['peak_abs'] > 0.1 and c['longest_quiet_s'] < 3.0)
    if loud_check:
        ok = ok and abs(m['lufs_i'] - TARGET) <= 0.5 and m['true_peak_dbtp'] <= -0.5
    if ref:
        ok = ok and c['corr_with_pre_encode'] > 0.98
    c['ok'] = bool(ok)
    all_ok &= ok
    checks.append(c)
report['checks'] = checks
report['all_ok'] = bool(all_ok)
report['built_utc'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
report['work_wavs_removed_after_check'] = 'pre-encode WAVs are deleted after the checks to save local disk; their sha256 are above and this script rebuilds them exactly'
json.dump(report, open(f'{WORK}/pack_report.json', 'w'), indent=1)
for c in checks:
    print(c['file'], 'ok' if c['ok'] else 'FAIL', c['bytes'], c['duration_s'], c['expected_s'], c['measure'],
          c['voiced_share'], c['longest_quiet_s'], c.get('corr_with_pre_encode'))
for letter, vid, d, names in BUILD:
    r = report['files'][f'Taylor_v11_{letter}_did_not_pass.mp3']
    print(letter, vid, 'gain', r['gain_db'], 'guard', r['peak_guard_applied'], 'same_as_montage', r['same_samples_as_judged_montage'])
print('C identical samples', c_identical)
print('ALL_OK', all_ok)
if all_ok:
    for letter in pre:
        os.remove(pre[letter])
    os.remove(comb_wav)
