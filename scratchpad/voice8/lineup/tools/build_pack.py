"""Build the round-8 listening pack (neutral names) from the screen lineup WAVs.

Usage: python -I build_pack.py <screen.json> <out_dir>

Per voice: verify source sha256 -> resample 44.1 kHz (soxr) -> pure gain to TARGET_LUFS ->
peak guard (alimiter at -1.5 dBFS, auto-level off, delay compensated; touches only the few
samples above -1.5 dBFS) -> 0.15 s fade in, 0.6 s fade out -> MP3 192 kb/s CBR mono.
Not-silent test: >40 % of 100 ms frames above -45 dBFS and no quiet run (< -55 dBFS) of 3 s or more
(the VCTK samples are single read sentences with ~1.5-2 s pauses between them, by design of the screen cut).
Combined: [1.0 s quiet][two-note chime][0.5 s quiet][voice] x10, then 1.0 s quiet, one MP3
with ID3 chapter marks, plus a timestamps list. Then verifies every MP3 (ffprobe duration,
full decode without errors, loudness, true peak, share of voiced frames, and a match against
its own pre-encode WAV so each file carries the right voice).
"""
import hashlib, json, os, subprocess, sys
import numpy as np
import soundfile as sf

TARGET_LUFS = -18.0
SR = 44100
FADE_IN = 0.15
FADE_OUT = 0.6
LIMIT_LIN = 10 ** (-1.5 / 20)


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
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af',
                        'ebur128=peak=true+sample', '-f', 'null', '-'], capture_output=True, text=True)
    out = {}
    sec = None
    for line in r.stderr.splitlines():
        s = line.strip()
        if s.startswith('Integrated loudness'):
            sec = 'I'
        elif s.startswith('Loudness range'):
            sec = 'LRA'
        elif s.startswith('Sample peak'):
            sec = 'SP'
        elif s.startswith('True peak'):
            sec = 'TP'
        elif s.startswith('I:') and sec == 'I':
            out['lufs_i'] = float(s.split()[1])
        elif s.startswith('LRA:') and sec == 'LRA':
            out['lra_lu'] = float(s.split()[1])
        elif s.startswith('Peak:') and sec in ('SP', 'TP'):
            out['sample_peak_dbfs' if sec == 'SP' else 'true_peak_dbtp'] = float(s.split()[1])
    return out


def probe_duration(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_name,sample_rate,channels,bit_rate',
             '-of', 'json', path])
    j = json.loads(r.stdout)
    st = j['streams'][0]
    return float(j['format']['duration']), st


def decode(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True)
    if r.returncode != 0 or r.stderr.strip():
        raise RuntimeError('decode problem %s: %s' % (path, r.stderr.decode()[-500:]))
    return np.frombuffer(r.stdout, dtype=np.float32)


def voiced_share(x, thr_db=-45.0, win=0.1):
    n = int(SR * win)
    k = len(x) // n
    fr = x[:k * n].reshape(k, n)
    rms = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-12)
    return float((rms > thr_db).mean())


def longest_quiet(x, thr_db=-55.0, win=0.1):
    n = int(SR * win)
    k = len(x) // n
    rms = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(axis=1)) + 1e-12)
    best = cur = 0
    for v in rms:
        cur = cur + 1 if v < thr_db else 0
        best = max(best, cur)
    return best * win


def best_corr(a, b, maxlag=4000):
    """Peak normalised cross-correlation of b against reference a, within +-maxlag samples."""
    n = min(len(a), len(b))
    a = a[:n].astype(np.float64)
    b = b[:n].astype(np.float64)
    L = 1 << int(np.ceil(np.log2(2 * n)))
    c = np.fft.irfft(np.fft.rfft(a, L) * np.conj(np.fft.rfft(b, L)), L)
    c = np.concatenate([c[-maxlag:], c[:maxlag + 1]])
    i = int(np.argmax(np.abs(c)))
    return float(c[i] / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)), i - maxlag


def chime():
    def tone(f, d):
        t = np.arange(int(SR * d)) / SR
        env = np.ones_like(t)
        r = int(SR * 0.008)
        ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, r))
        env[:r] = ramp
        env[-r:] = ramp[::-1]
        return 0.10 * np.sin(2 * np.pi * f * t) * env
    return np.concatenate([tone(784.0, 0.11), np.zeros(int(SR * 0.04)), tone(1174.7, 0.16)]).astype(np.float32)


def fmt_ts(s):
    m = int(s // 60)
    return '%d:%04.1f' % (m, s - 60 * m)


def main():
    screen_json, out_dir = sys.argv[1], sys.argv[2]
    work = os.path.join(out_dir, 'work')
    os.makedirs(work, exist_ok=True)
    lineup = json.load(open(screen_json))['lineup']
    report = {'target_lufs': TARGET_LUFS, 'sample_rate_hz': SR, 'mp3': '192 kb/s CBR, mono, libmp3lame',
              'chain': 'soxr resample to 44.1 kHz (precision 28); pure gain to %.1f LUFS (ITU BS.1770, ffmpeg ebur128); '
                       'alimiter limit -1.5 dBFS (auto-level off, latency compensated) as a peak guard; '
                       'fade in %.2f s, fade out %.2f s; no EQ, no denoise, no pitch or formant change' % (TARGET_LUFS, FADE_IN, FADE_OUT),
              'voices': []}
    seg_audio = []
    for e in sorted(lineup, key=lambda x: x['slot']):
        n = e['slot']
        name = 'Voice_%02d' % n
        src = e['listen_file']
        got = sha256(src)
        if got != e['sha256']:
            raise SystemExit('sha256 mismatch for %s: %s != %s' % (src, got, e['sha256']))
        m_src = ebur128(src)
        dur_src = sf.info(src).duration
        gain = TARGET_LUFS - m_src['lufs_i']
        mid = os.path.join(work, name + '_44k.wav')
        af = ('aresample=%d:resampler=soxr:precision=28,volume=%.3fdB,'
              'alimiter=limit=%.6f:attack=5:release=50:level=0:latency=1,'
              'afade=t=in:st=0:d=%.2f,afade=t=out:st=%.4f:d=%.2f') % (SR, gain, LIMIT_LIN, FADE_IN, dur_src - FADE_OUT, FADE_OUT)
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', mid])
        m_mid = ebur128(mid)
        # tiny trim of residual offset after the peak guard (pure gain, < 0.3 dB)
        resid = TARGET_LUFS - m_mid['lufs_i']
        x = sf.read(mid, dtype='float32')[0]
        if abs(resid) >= 0.05:
            x = (x * 10 ** (resid / 20)).astype(np.float32)
            sf.write(mid, x, SR, subtype='FLOAT')
            m_mid = ebur128(mid)
        mp3 = os.path.join(out_dir, name + '.mp3')
        run(['ffmpeg', '-v', 'error', '-y', '-i', mid, '-c:a', 'libmp3lame', '-b:a', '192k', '-ac', '1', '-ar', str(SR),
             '-id3v2_version', '3', '-metadata', 'title=Voice %02d' % n, '-metadata', 'album=Taylor voice lineup (round 8)',
             '-metadata', 'track=%d/10' % n, '-metadata', 'comment=Source and licence: see LINEUP.md', mp3])
        seg_audio.append((n, x))
        report['voices'].append({'slot': n, 'file': name + '.mp3', 'id': e['id'], 'source_wav': src,
                                 'source_wav_sha256': got, 'source_duration_s': round(dur_src, 3),
                                 'source_measure': m_src, 'gain_db': round(gain, 2),
                                 'pre_encode_wav': mid, 'pre_encode_sha256': sha256(mid), 'pre_encode_measure': m_mid})
    # combined
    ch = chime()
    sil = lambda s: np.zeros(int(SR * s), dtype=np.float32)
    parts, ts, t = [], [], 0.0
    for n, x in seg_audio:
        for p in (sil(1.0),):
            parts.append(p); t += len(p) / SR
        chime_at = t
        parts.append(ch); t += len(ch) / SR
        parts.append(sil(0.5)); t += 0.5
        start = t
        parts.append(x); t += len(x) / SR
        ts.append({'slot': n, 'label': 'Voice %02d' % n, 'chime_s': round(chime_at, 2), 'start_s': round(start, 2),
                   'end_s': round(t, 2), 'start': fmt_ts(start), 'end': fmt_ts(t)})
    parts.append(sil(1.0)); t += 1.0
    allx = np.concatenate(parts)
    comb_wav = os.path.join(work, 'ALL_VOICES_44k.wav')
    sf.write(comb_wav, allx, SR, subtype='FLOAT')
    meta = os.path.join(work, 'chapters.ffmeta')
    with open(meta, 'w') as f:
        f.write(';FFMETADATA1\ntitle=Taylor voice lineup (round 8), all voices\nalbum=Taylor voice lineup (round 8)\n'
                'comment=Each voice starts after a two-note chime. Sources and licences: see LINEUP.md\n')
        for i, s in enumerate(ts):
            beg = int(s['chime_s'] * 1000)
            end = int((ts[i + 1]['chime_s'] if i + 1 < len(ts) else t) * 1000)
            f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n' % (beg, end, s['label']))
    comb = os.path.join(out_dir, 'ALL_VOICES_lineup.mp3')
    run(['ffmpeg', '-v', 'error', '-y', '-i', comb_wav, '-i', meta, '-map', '0:a', '-map_metadata', '1', '-map_chapters', '1',
         '-c:a', 'libmp3lame', '-b:a', '192k', '-ac', '1', '-ar', str(SR), '-id3v2_version', '3', comb])
    with open(os.path.join(out_dir, 'ALL_VOICES_timestamps.txt'), 'w') as f:
        f.write('ALL_VOICES_lineup.mp3: each voice starts right after a short two-note chime.\n'
                'Times are minutes:seconds from the start of the file.\n\n')
        for s in ts:
            f.write('%s  starts %s  ends %s\n' % (s['label'], s['start'], s['end']))
        f.write('\nTotal length %s\n' % fmt_ts(t))
    report['combined'] = {'file': 'ALL_VOICES_lineup.mp3', 'pre_encode_wav': comb_wav, 'pre_encode_sha256': sha256(comb_wav),
                          'layout': '1.0 s quiet, chime (784 Hz 0.11 s, 0.04 s gap, 1175 Hz 0.16 s, -20 dBFS), 0.5 s quiet, voice; 1.0 s quiet at the end',
                          'timestamps': ts, 'duration_s': round(t, 2)}
    # verify every mp3
    checks = []
    refs = {v['file']: v['pre_encode_wav'] for v in report['voices']}
    refs['ALL_VOICES_lineup.mp3'] = comb_wav
    for fn in ['Voice_%02d.mp3' % v['slot'] for v in report['voices']] + ['ALL_VOICES_lineup.mp3']:
        p = os.path.join(out_dir, fn)
        dur, st = probe_duration(p)
        y = decode(p)
        ref = sf.read(refs[fn], dtype='float32')[0]
        corr, lag = best_corr(ref, y)
        m = ebur128(p)
        c = {'file': fn, 'sha256': sha256(p), 'bytes': os.path.getsize(p), 'ffprobe_duration_s': round(dur, 3),
             'codec': st.get('codec_name'), 'sample_rate': st.get('sample_rate'), 'channels': st.get('channels'),
             'bit_rate': st.get('bit_rate'), 'decoded_ok': True, 'decoded_duration_s': round(len(y) / SR, 3),
             'max_abs': round(float(np.abs(y).max()), 4), 'voiced_share_100ms_gt_-45dBFS': round(voiced_share(y), 3),
             'longest_quiet_run_lt_-55dBFS_s': round(longest_quiet(y), 2),
             'corr_vs_pre_encode': round(corr, 5), 'lag_samples': lag}
        c.update(m)
        ok = (c['ffprobe_duration_s'] > 1 and c['max_abs'] > 0.05 and c['voiced_share_100ms_gt_-45dBFS'] > 0.4
              and c['longest_quiet_run_lt_-55dBFS_s'] < 3.0
              and corr > 0.98 and c.get('true_peak_dbtp', 0) < 0)
        if fn.startswith('Voice_'):
            ok = ok and 20.0 <= dur <= 30.5 and abs(c['lufs_i'] - TARGET_LUFS) <= 0.5
        c['pass'] = bool(ok)
        checks.append(c)
    report['verify'] = checks
    with open(os.path.join(work, 'build_report.json'), 'w') as f:
        json.dump(report, f, indent=1)
    for c in checks:
        print('%-24s %6.2fs  I %6.1f  TP %5.1f  voiced %.2f  corr %.4f  %s' % (
            c['file'], c['ffprobe_duration_s'], c['lufs_i'], c.get('true_peak_dbtp', 99),
            c['voiced_share_100ms_gt_-45dBFS'], c['corr_vs_pre_encode'], 'PASS' if c['pass'] else 'FAIL'))
    for s in ts:
        print(s['label'], s['start'], s['end'])
    print('total', fmt_ts(t))


if __name__ == '__main__':
    main()
