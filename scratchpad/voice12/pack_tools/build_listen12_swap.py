"""GRUFF SWAP (8 Dec, after verify): rebuild the gruff file from G_noflat with the same chain, keep smooth / blend / round-11 A
MP3s untouched (their pre-encode audio is rebuilt in RAM only, for ALL_V12.mp3, and must hash equal to the first pack's record),
then rebuild ALL_V12.mp3 and its timestamps in the same order. The first gruff pick nG was withheld: after packing, the youth
meter flagged its lines 1-5 as a possible minor (child 0.335 > 0.30). Copy of build_listen12.py; original docstring follows.

Build the round-12 listening pack in voice12/listen/ (run with the find_acting venv python, -I).
Adapted from voice11/pack_tools/build_listen.py (same chain, same checks).

No variant passed every gate this round, so the judge's pick for each delivery is packed, labelled "did not pass":
  Taylor_v12_gruff_did_not_pass.mp3  = nG     (best G by the judge's rule)
  Taylor_v12_smooth_did_not_pass.mp3 = P_flat (best P and best overall)
  Taylor_v12_blend_did_not_pass.mp3  = nBf    (best B)
  Taylor_v11_A_for_comparison.mp3    = byte copy of round 11's Taylor_v11_A_did_not_pass.mp3 (MX6; it still ranks
                                       above every new gruff and blend voice; re-judged this round from the same line files)
New files: the 10 judged line files (24 kHz) in order with 0.6 s gaps -> soxr to 44.1 kHz -> ONE gain to -18 LUFS ->
peak guard only if the true peak would pass -1 dBTP (lookahead limiter, auto-level off) -> MP3 192 kb/s CBR mono 44.1 kHz.
Judged-file check: P_flat line files byte-identical to the judged server files (sha256); nG / nBf local copies differ
from the server copies only in the WAV header, so their decoded 16-bit samples are hashed and compared with the judge's
record (pcm_local_nat.txt == pcm_pod_nat.txt).
ALL_V12.mp3 (128 kb/s mono): [1.0 s quiet][chime][0.5 s quiet][voice] for: gruff, smooth, blend, round 11 A; 1.0 s quiet at end.
Then verifies every MP3: full decode, duration, codec/rate/channels/bitrate, loudness, true peak, voiced share,
longest quiet run, size under 7 MB, and a match against its own pre-encode audio.
"""
import datetime, hashlib, json, os, shutil, subprocess
import numpy as np
import soundfile as sf

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = f'{S}/voice12'
OUT = f'{V}/listen'
WORK = '/dev/shm/v12swap_work'  # big temp files in RAM; report goes to REPORT_DIR
REPORT_DIR = f'{V}/pack_work'
OLD_REPORT = json.load(open(f'{REPORT_DIR}/withheld/pack_report_before_swap.json'))
LOCAL_SHA = f'{V}/judge/res/local_sha.json'
PCM_LOCAL = f'{V}/judge/res/pcm_local_nat.txt'
PCM_POD = f'{V}/judge/res/pcm_pod_nat.txt'
V11A = f'{S}/voice11/listen/Taylor_v11_A_did_not_pass.mp3'
V11A_SHA = '47b5c343531d0661'  # prefix from round-11 PROVENANCE.json; full value read from that file below
SR = 44100
TARGET = -18.0
TP_MAX = -1.0
GAP = 0.6
MAX_BYTES = 7 * 1024 * 1024
ALBUM = 'Taylor voice round 12'
os.makedirs(OUT, exist_ok=True)
os.makedirs(WORK, exist_ok=True)

LABEL = {
    'gruff': 'Taylor v12 gruff (did not pass): the gruffest of the gruff tries, bets split 3-3, but still not heard as gruff',
    'smooth': 'Taylor v12 smooth put-on (did not pass): best of the round, most natural, missed only the can\'t-tell check',
    'blend': 'Taylor v12 blend (did not pass): most real-sounding Southern accent of the round, not heard as gruff',
    'v11A': 'Taylor v11 A (for comparison): round 11\'s closest voice, judged again this round',
}
BUILD = [  # name, internal id, local dir, judged server dir, check mode
    ('gruff', 'G_noflat', f'{V}/build_gruff/G_noflat', '/workspace/taylor/voice12/build_gruff/G_noflat', 'bytes'),
    ('smooth', 'P_flat', f'{V}/build_gruff/P_flat', '/workspace/taylor/voice12/build_gruff/P_flat', 'bytes'),
    ('blend', 'nBf', f'{V}/build_nat/nBf', '/workspace/taylor/voice12/build_nat/pack/nBf', 'pcm'),
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def pcm16_sha(p):
    x, _ = sf.read(p, dtype='int16')
    return hashlib.sha256(x.tobytes()).hexdigest()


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
          'mp3': '192 kb/s CBR, mono, 44.1 kHz, libmp3lame (ALL_V12.mp3: 128 kb/s)', 'eligible_picks': 0,
          'note': 'no variant passed all seven gates; the judge\'s pick for smooth and blend is packed and labelled did not pass; '
                  'gruff swap: the judge\'s first gruff pick (nG) was withheld after packing (youth meter possible-minor flag on lines 1-5, '
                  'child 0.335 > 0.30) and replaced by G_noflat, the gruff voice with the widest margin under the limit',
          'files': {}}

want = json.load(open(LOCAL_SHA))
pcm_rec = {}
for line in open(PCM_LOCAL):
    k, v = line.split()
    pcm_rec[k] = v
assert open(PCM_LOCAL).read() == open(PCM_POD).read(), 'judge pcm records differ'
pre, expect = {}, {}

# ---------- the three picks: built from the judged line files
for name, vid, d, podd, mode in BUILD:
    lines = []
    for n in range(10):
        p = f'{d}/l{n}.wav'
        h = sha256(p)
        if mode == 'bytes':
            assert want.get(f'{podd}/l{n}.wav') == h, f'not the judged file: {p}'
            how = 'sha256 equal to the judged server file'
        else:
            ph = pcm16_sha(p)
            assert pcm_rec.get(f'{vid}/l{n}') == ph[:16], f'not the judged audio: {p}'
            how = 'decoded 16-bit samples equal to the judged server file (only the WAV header differs)'
        info = sf.info(p)
        lines.append({'line': n + 1, 'file': p, 'sha256': h, 'judged_server_sha256': want.get(f'{podd}/l{n}.wav'),
                      'judged_check': how, 'sr': info.samplerate, 'channels': info.channels,
                      'dur_s': round(info.frames / info.samplerate, 3)})
    parts = []
    for n, l in enumerate(lines):
        x, sr = sf.read(l['file'], dtype='float32')
        assert sr == 24000 and x.ndim == 1
        parts.append(x)
        if n < len(lines) - 1:
            parts.append(np.zeros(int(round(24000 * GAP)), dtype=np.float32))
    raw24 = np.concatenate(parts)
    mont, _ = sf.read(f'{d}/montage_all10.wav', dtype='float32')
    same_as_montage = bool(len(mont) == len(raw24) and np.max(np.abs(mont - raw24)) < 2e-4)
    raw24_wav = f'{WORK}/{name}_raw24k.wav'
    sf.write(raw24_wav, raw24, 24000, subtype='FLOAT')
    raw44_wav = f'{WORK}/{name}_raw44k.wav'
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
    pre_wav = f'{WORK}/Taylor_v12_{name}_44k.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw44_wav, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre_wav])
    m1 = ebur128(pre_wav)
    gain_first, ebur_first = gain, m1['lufs_i']
    if guard and abs(m1['lufs_i'] - TARGET) > 0.15:  # the peak guard took some loudness: one correction of the single gain
        gain = round(gain + (TARGET - m1['lufs_i']), 2)
        af = f'volume={gain}dB' + af[af.index(','):]
        run(['ffmpeg', '-v', 'error', '-y', '-i', raw44_wav, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre_wav])
        m1 = ebur128(pre_wav)
    fn_mp3 = f'Taylor_v12_{name}_did_not_pass.mp3'
    pre[name] = pre_wav
    if name != 'gruff':  # untouched file: same pre-encode audio as the first pack, MP3 not rewritten
        assert sha256(pre_wav) == OLD_REPORT['files'][fn_mp3]['pre_encode_sha256'], f'pre-encode audio changed: {name}'
        assert OLD_REPORT['files'][fn_mp3]['gain_db'] == gain, f'gain changed: {name}'
        report['files'][fn_mp3] = OLD_REPORT['files'][fn_mp3]
        report['files'][fn_mp3]['kept_unchanged_in_gruff_swap'] = 'MP3 not rewritten; pre-encode audio rebuilt in RAM and hash-equal to the first pack'
        expect[fn_mp3] = (pre_wav, sum(l['dur_s'] for l in lines) + 9 * GAP, True, 192000)
        os.remove(raw24_wav)
        os.remove(raw44_wav)
        continue
    mp3(pre_wav, f'{OUT}/{fn_mp3}', LABEL[name])
    expect[fn_mp3] = (pre_wav, sum(l['dur_s'] for l in lines) + 9 * GAP, True, 192000)
    report['files'][fn_mp3] = {
        'what': LABEL[name] + ' (internal id %s); his 10 test lines in order' % vid,
        'internal_id': vid, 'delivery': name, 'passed_all_gates': False,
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

# ---------- round 11 A: byte copy, for comparison
p11 = json.load(open(f'{S}/voice11/listen/PROVENANCE.json'))
v11a_full = [f['sha256'] for f in p11['files'] if f['file'] == 'Taylor_v11_A_did_not_pass.mp3'][0]
assert v11a_full.startswith(V11A_SHA) and sha256(V11A) == v11a_full, 'round-11 A file changed'
for n in range(10):  # the round-12 judge heard exactly these round-11 line files; the round-11 MP3 was built from them
    p = f'{S}/voice11/build_mix/MX6/l{n}.wav'
    assert want.get(f'/workspace/taylor/voice11/build_mix/pack/MX6/l{n}.wav') == sha256(p), f'not the judged file: {p}'
fn_a = 'Taylor_v11_A_for_comparison.mp3'
assert sha256(f'{OUT}/{fn_a}') == v11a_full  # already in the pack: not copied again
assert sha256(f'{OUT}/{fn_a}') == v11a_full
d11a, _ = probe(V11A)
expect[fn_a] = (None, d11a, True, 192000)
report['files'][fn_a] = {
    'what': LABEL['v11A'] + ' (internal id MX6); his 10 test lines in order',
    'internal_id': 'MX6', 'passed_all_gates': False,
    'copied_from': 'round 11 pack file Taylor_v11_A_did_not_pass.mp3 (byte copy, new file name only; its own title tag still says round 11 A, did not pass)',
    'sha256': v11a_full,
    'judged_line_files_sha_checked': 'the 10 round-11 line files it was built from are the exact files re-judged this round (sha256)'}

# ---------- combined, 128 kb/s
seq = [(LABEL['gruff'], sf.read(pre['gruff'], dtype='float32')[0]),
       (LABEL['smooth'], sf.read(pre['smooth'], dtype='float32')[0]),
       (LABEL['blend'], sf.read(pre['blend'], dtype='float32')[0]),
       (LABEL['v11A'], decode(f'{OUT}/{fn_a}'))]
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
comb_wav = f'{WORK}/ALL_V12_44k.wav'
sf.write(comb_wav, np.concatenate(pieces), SR, subtype='FLOAT')
meta = f'{REPORT_DIR}/chapters.ffmeta'
with open(meta, 'w') as f:
    f.write(';FFMETADATA1\ntitle=Taylor voice round 12, all voices\nalbum=%s\n'
            'comment=Each voice starts after a two-note chime. No voice passed every check. See LISTEN.md\n' % ALBUM)
    for i, s in enumerate(ts):
        beg = int(s['chime_s'] * 1000)
        end = int((ts[i + 1]['chime_s'] if i + 1 < len(ts) else t) * 1000)
        f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n' % (beg, end, s['label'].replace('=', '-')))
mp3(comb_wav, f'{OUT}/ALL_V12.mp3', None, kbps=128, meta_file=meta)
with open(f'{OUT}/ALL_V12_timestamps.txt', 'w') as f:
    f.write('ALL_V12.mp3: each voice starts right after a short two-note chime (no speech between voices).\n'
            'Times are minutes:seconds from the start of the file.\n'
            'None of these voices passed every check. They are here for your ear only.\n\n')
    for s in ts:
        f.write('%-112s starts %s  ends %s\n' % (s['label'], s['start'], s['end']))
    f.write('\nTotal length %s\n' % fmt_ts(t))
report['files']['ALL_V12.mp3'] = {
    'what': 'gruff, smooth put-on, blend (all did not pass), then round 11 A for comparison, each after a short two-note chime; 128 kb/s mono',
    'layout': '1.0 s quiet, chime (784 Hz 0.11 s, 0.04 s gap, 1175 Hz 0.16 s, -20 dBFS), 0.5 s quiet, voice; 1.0 s quiet at the end',
    'timestamps': ts, 'duration_s': round(t, 2), 'pre_encode_sha256': sha256(comb_wav),
    'parts': ['Taylor_v12_gruff, _smooth and _blend pre-encode WAVs (the same audio as their MP3s)',
              'Taylor_v11_A_for_comparison.mp3 decoded to 44.1 kHz (no gain change; already -18 LUFS)']}
expect['ALL_V12.mp3'] = (comb_wav, t, False, 128000)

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
json.dump(report, open(f'{REPORT_DIR}/pack_report.json', 'w'), indent=1)
for c in checks:
    print(c['file'], 'ok' if c['ok'] else 'FAIL', c['bytes'], c['duration_s'], c['expected_s'], c['measure'],
          c['voiced_share'], c['longest_quiet_s'], c.get('corr_with_pre_encode'))
for name, vid, d, podd, mode in BUILD:
    r = report['files'][f'Taylor_v12_{name}_did_not_pass.mp3']
    print(name, vid, 'gain', r['gain_db'], 'guard', r['peak_guard_applied'], 'same_as_montage', r['same_samples_as_judged_montage'])
print('ALL_OK', all_ok)
if all_ok:
    for name in pre:
        os.remove(pre[name])
    os.remove(comb_wav)
