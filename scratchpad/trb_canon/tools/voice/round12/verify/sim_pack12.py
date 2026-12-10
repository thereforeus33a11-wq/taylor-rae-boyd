"""voice12 VERIFY (extra, read-only on the pack): rebuild the pack's audio chain for a voice in a scratch dir
(10 judged lines + 0.6 s gaps -> soxr 44.1 kHz -> one gain to -18 LUFS -> -1.5 dBFS oversampled peak guard if needed ->
MP3 192 kb/s -> decode) and cut full / lines 1-5 / lines 6-10, so the youth meter can be run on packed-equivalent audio.
Writes only under the given out dir. Usage: python -I sim_pack12.py out_dir name=line_dir [name=line_dir ...]"""
import sys, subprocess, json
import numpy as np
import soundfile as sf

OUT = sys.argv[1]
TARGET, TP_MAX, GAP = -18.0, -1.0, 0.6


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1500:])
    return r


def ebur(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    out, sec = {}, None
    for line in r.stderr.splitlines():
        s = line.strip()
        if s.startswith('Integrated loudness'): sec = 'I'
        elif s.startswith('True peak'): sec = 'TP'
        elif s.startswith('I:') and sec == 'I': out['I'] = float(s.split()[1])
        elif s.startswith('Peak:') and sec == 'TP': out['TP'] = float(s.split()[1])
    return out


for arg in sys.argv[2:]:
    name, d = arg.split('=', 1)
    parts, lens = [], []
    for n in range(10):
        x, sr = sf.read(f'{d}/l{n}.wav', dtype='float32')
        assert sr == 24000 and x.ndim == 1
        parts.append(x); lens.append(len(x))
        if n < 9:
            parts.append(np.zeros(int(round(24000 * GAP)), dtype=np.float32))
    raw24 = f'{OUT}/{name}_raw24.wav'
    sf.write(raw24, np.concatenate(parts), 24000, subtype='FLOAT')
    raw44 = f'{OUT}/{name}_raw44.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw24, '-af', 'aresample=44100:resampler=soxr:precision=28', '-ac', '1', '-c:a', 'pcm_f32le', raw44])
    m0 = ebur(raw44)
    gain = round(TARGET - m0['I'], 2)
    guard = (m0['TP'] + gain) > TP_MAX
    af = f'volume={gain}dB'
    if guard:
        lim = 10 ** ((TP_MAX - 0.5) / 20)
        af += (f',aresample=176400:resampler=soxr,alimiter=limit={lim:.4f}:attack=1:release=60:level=disabled:latency=1,'
               'aresample=44100:resampler=soxr')
    pre = f'{OUT}/{name}_pre44.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', raw44, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre])
    m1 = ebur(pre)
    if guard and abs(m1['I'] - TARGET) > 0.15:
        gain = round(gain + (TARGET - m1['I']), 2)
        af = f'volume={gain}dB' + af[af.index(','):]
        run(['ffmpeg', '-v', 'error', '-y', '-i', raw44, '-af', af, '-ac', '1', '-c:a', 'pcm_f32le', pre])
    mp3 = f'{OUT}/{name}.mp3'
    run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-c:a', 'libmp3lame', '-b:a', '192k', '-ac', '1', '-ar', '44100', mp3])
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, dtype='<f4')
    # line starts at 44.1 kHz (pack layout, no lead-in)
    starts, pos = [], 0
    for n in range(10):
        starts.append(int(round(pos * 44100 / 24000))); pos += lens[n] + int(round(24000 * GAP))
    end5 = starts[4] + int(round(lens[4] * 44100 / 24000))
    end10 = starts[9] + int(round(lens[9] * 44100 / 24000))
    sf.write(f'{OUT}/{name}_full_44k.wav', y, 44100, subtype='PCM_16')
    sf.write(f'{OUT}/{name}_h1_44k.wav', y[starts[0]:end5], 44100, subtype='PCM_16')
    sf.write(f'{OUT}/{name}_h2_44k.wav', y[starts[5]:end10], 44100, subtype='PCM_16')
    for p in (raw24, raw44, pre):
        import os; os.remove(p)
    print(name, 'gain', gain, 'guard', guard, 'dur', round(len(y) / 44100, 2), flush=True)
