"""Build the round-9 listening pack in voice9/listen/ (run with the find_acting venv python, -I).

Taylor_A.mp3: the 10 judged line files (l01..l10.wav, 24 kHz) in order with 0.6 s gaps ->
resample to 44.1 kHz (soxr, needed because 192 kb/s MP3 is not allowed at 24 kHz) -> ONE gain to -18 LUFS ->
peak guard only if the true peak would pass -1 dBTP (lookahead limiter, auto-level off) -> MP3 192 kb/s CBR mono.
Starting_point_Voice02.mp3: byte copy of the lineup Voice 02 file (already -18 LUFS, 44.1 kHz, 192 kb/s mono).
ALL_TAYLOR_VOICES.mp3: [1.0 s quiet][chime][0.5 s quiet][voice] for the starting point, then Taylor A; 1.0 s quiet at the end.
Then verifies every MP3: full decode without errors, duration, codec/rate/channels/bitrate, loudness, true peak,
share of voiced frames, longest quiet run, and a match against its own pre-encode WAV.
"""
import hashlib, json, os, shutil, subprocess, sys
import numpy as np
import soundfile as sf

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
OUT = f'{S}/voice9/listen'
WORK = f'{S}/voice9/pack_work'
SRC_DIR = f'{S}/voice9/build_light/light_d85_U'
VOICE02 = f'{S}/voice8/lineup/Voice_02.mp3'
VOICE02_SHA = 'a4b7cf73b3dfd811dc19c368228305ce764600db1c35a0fd01713ac5041f82b6'
LOCAL_SHA = f'{S}/voice9/judge/local_sha.txt'
SR = 44100
TARGET = -18.0
TP_MAX = -1.0
GAP = 0.6
os.makedirs(OUT, exist_ok=True)
os.makedirs(WORK, exist_ok=True)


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


def decode(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR),
                        '-af', 'aresample=resampler=soxr:precision=28', '-'], capture_output=True)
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


def mp3(src_wav, dst, title, meta_file=None):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src_wav]
    if meta_file:
        cmd += ['-i', meta_file, '-map', '0:a', '-map_metadata', '1', '-map_chapters', '1']
    else:
        cmd += ['-metadata', f'title={title}']
    cmd += ['-c:a', 'libmp3lame', '-b:a', '192k', '-ac', '1', '-ar', str(SR), '-id3v2_version', '3', dst]
    run(cmd)


report = {'built_utc': None, 'target_lufs': TARGET, 'true_peak_max_dbtp': TP_MAX, 'gap_s': GAP,
          'mp3': '192 kb/s CBR, mono, 44.1 kHz, libmp3lame', 'files': {}}

# ---------- inputs: check they are exactly the judged files
want = {}
for line in open(LOCAL_SHA):
    h, p = line.split()
    if p.startswith('pack/light_d85_U/'):
        want[os.path.basename(p)] = h
lines = []
for i in range(1, 11):
    p = f'{SRC_DIR}/l{i:02d}.wav'
    h = sha256(p)
    assert h == want[os.path.basename(p)], f'sha mismatch {p}'
    info = sf.info(p)
    lines.append({'line': i, 'file': p, 'sha256': h, 'sr': info.samplerate, 'channels': info.channels,
                  'dur_s': round(info.frames / info.samplerate, 3)})
assert sha256(VOICE02) == VOICE02_SHA

# ---------- Taylor A: concatenate at 24 kHz with 0.6 s gaps (no other change)
parts = []
for n, l in enumerate(lines):
    x, sr = sf.read(l['file'], dtype='float32')
    assert sr == 24000 and x.ndim == 1
    parts.append(x)
    if n < len(lines) - 1:
        parts.append(np.zeros(int(round(24000 * GAP)), dtype=np.float32))
raw24 = np.concatenate(parts)
raw24_wav = f'{WORK}/Taylor_A_raw24k.wav'
sf.write(raw24_wav, raw24, 24000, subtype='FLOAT')
# same as the montage the judges heard? (that montage was built the same way)
mont, _ = sf.read(f'{SRC_DIR}/montage_all10.wav', dtype='float32')
same_as_montage = bool(len(mont) == len(raw24) and np.max(np.abs(mont - raw24)) < 2e-4)
raw44_wav = f'{WORK}/Taylor_A_raw44k.wav'
run(['ffmpeg', '-v', 'error', '-y', '-i', raw24_wav, '-af', 'aresample=44100:resampler=soxr:precision=28',
     '-ac', '1', '-c:a', 'pcm_f32le', raw44_wav])
m0 = ebur128(raw44_wav)
gain = round(TARGET - m0['lufs_i'], 2)
guard = (m0['true_peak_dbtp'] + gain) > TP_MAX
af = f'volume={gain}dB'
if guard:
    lim = 10 ** ((TP_MAX - 0.5) / 20)  # -1.5 dBFS ceiling, oversampled, auto-level off
    af += f',aresample=176400:resampler=soxr,alimiter=limit={lim:.4f}:attack=1:release=60:level=disabled:latency=1,aresample=44100:resampler=soxr'
pre_a = f'{WORK}/Taylor_A_44k.wav'
run(['ffmpeg', '-v', 'error', '-y', '-i', raw44_wav, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre_a])
m1 = ebur128(pre_a)
mp3(pre_a, f'{OUT}/Taylor_A.mp3', 'Taylor A (round 9), 10 test lines')
report['files']['Taylor_A.mp3'] = {
    'what': 'Taylor A: the one built voice that passed every check (internal id light_d85_U), the 10 test lines in order',
    'inputs_in_order': lines, 'same_samples_as_judged_montage': same_as_montage,
    'steps': ['concatenate l01..l10 with 0.6 s digital silence between lines (24 kHz)',
              'resample 24 kHz -> 44.1 kHz (soxr, precision 28)',
              f'one gain for the whole file: {gain:+.2f} dB (measured {m0["lufs_i"]} LUFS -> {TARGET})',
              ('peak guard: lookahead limiter at -1.5 dBFS, 4x oversampled, auto-level off (only samples above the ceiling are touched)'
               if guard else 'peak guard not needed (true peak after gain stays under -1 dBTP); not applied'),
              'MP3 192 kb/s CBR mono'],
    'gain_db': gain, 'peak_guard_applied': guard, 'measure_before': m0, 'measure_pre_encode': m1,
    'pre_encode_wav': pre_a, 'pre_encode_sha256': sha256(pre_a)}

# ---------- starting point: byte copy
shutil.copy2(VOICE02, f'{OUT}/Starting_point_Voice02.mp3')
report['files']['Starting_point_Voice02.mp3'] = {
    'what': 'byte-for-byte copy of lineup Voice 02 (her own speech, the source you chose); no processing in this stage',
    'copied_from': VOICE02, 'sha256': VOICE02_SHA}

# ---------- combined
seq = [('Starting point (Voice 02 from the lineup, her own speech)', decode(f'{OUT}/Starting_point_Voice02.mp3')),
       ('Taylor A', sf.read(pre_a, dtype='float32')[0])]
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
comb_wav = f'{WORK}/ALL_TAYLOR_VOICES_44k.wav'
sf.write(comb_wav, np.concatenate(pieces), SR, subtype='FLOAT')
meta = f'{WORK}/chapters.ffmeta'
with open(meta, 'w') as f:
    f.write(';FFMETADATA1\ntitle=Taylor voice round 9, all voices\nalbum=Taylor voice round 9\n'
            'comment=Each voice starts after a two-note chime. See LISTEN.md\n')
    for i, s in enumerate(ts):
        beg = int(s['chime_s'] * 1000)
        end = int((ts[i + 1]['chime_s'] if i + 1 < len(ts) else t) * 1000)
        f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n' % (beg, end, s['label']))
mp3(comb_wav, f'{OUT}/ALL_TAYLOR_VOICES.mp3', None, meta)
with open(f'{OUT}/ALL_TAYLOR_VOICES_timestamps.txt', 'w') as f:
    f.write('ALL_TAYLOR_VOICES.mp3: each voice starts right after a short two-note chime.\n'
            'Times are minutes:seconds from the start of the file.\n\n')
    for s in ts:
        f.write('%-58s starts %s  ends %s\n' % (s['label'], s['start'], s['end']))
    f.write('\nTotal length %s\n' % fmt_ts(t))
report['files']['ALL_TAYLOR_VOICES.mp3'] = {
    'what': 'starting point, then Taylor A, each after a short two-note chime',
    'layout': '1.0 s quiet, chime (784 Hz 0.11 s, 0.04 s gap, 1175 Hz 0.16 s, -20 dBFS), 0.5 s quiet, voice; 1.0 s quiet at the end',
    'timestamps': ts, 'duration_s': round(t, 2), 'pre_encode_wav': comb_wav, 'pre_encode_sha256': sha256(comb_wav),
    'parts': ['Starting_point_Voice02.mp3 decoded to 44.1 kHz (no gain change; it is already at -18 LUFS)',
              'Taylor_A pre-encode WAV (the same audio as Taylor_A.mp3)']}

# ---------- verify every mp3
expect = {'Taylor_A.mp3': (pre_a, sum(l['dur_s'] for l in lines) + 9 * GAP),
          'Starting_point_Voice02.mp3': (None, 25.0),
          'ALL_TAYLOR_VOICES.mp3': (comb_wav, t)}
checks, all_ok = [], True
for fn, (ref, exp_dur) in expect.items():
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
          and abs(int(c['bit_rate']) - 192000) < 2000 and abs(dur - exp_dur) < 0.15
          and c['voiced_share'] > 0.4 and c['peak_abs'] > 0.1 and c['longest_quiet_s'] < 3.0)
    if fn != 'ALL_TAYLOR_VOICES.mp3':
        ok = ok and abs(m['lufs_i'] - TARGET) <= 0.5 and m['true_peak_dbtp'] <= -0.5
    if ref:
        ok = ok and c['corr_with_pre_encode'] > 0.98
    c['ok'] = bool(ok)
    all_ok &= ok
    checks.append(c)
report['checks'] = checks
report['all_ok'] = bool(all_ok)
import datetime
report['built_utc'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
json.dump(report, open(f'{WORK}/pack_report.json', 'w'), indent=1)
for c in checks:
    print(c['file'], 'ok' if c['ok'] else 'FAIL', c['duration_s'], c['expected_s'], c['measure'], c['voiced_share'],
          c['longest_quiet_s'], c.get('corr_with_pre_encode'))
print('gain', gain, 'guard', guard, 'same_as_montage', same_as_montage, 'ALL_OK', all_ok)
