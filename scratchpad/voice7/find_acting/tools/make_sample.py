"""Build a 16 kHz mono screening sample from clips of ONE speaker.
Usage: python make_sample.py <out.wav> <target_s> <clip>[@start:dur] ...
Each clip: leading/trailing silence trimmed, 0.35 s gap after; stops once target_s is reached (last clip cut)."""
import subprocess, sys, os, tempfile, shutil

out, target = sys.argv[1], float(sys.argv[2])
clips = sys.argv[3:]
tmp = tempfile.mkdtemp(prefix='mks_')
TRIM = ('silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.05,areverse,'
        'silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.05,areverse')


def dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                       capture_output=True, text=True).stdout.strip()
    return float(r or 0)


parts, total = [], 0.0
try:
    for i, c in enumerate(clips):
        if total >= target * (3 if os.environ.get('COMPRESS') else 1): break
        src, ss, dd = c, None, None
        if '@' in c:
            src, rng = c.rsplit('@', 1)
            ss, dd = rng.split(':')
        p = os.path.join(tmp, f'{i:04d}.wav')
        cmd = ['ffmpeg', '-v', 'error', '-y']
        if ss: cmd += ['-ss', ss]
        if dd: cmd += ['-t', dd]
        cmd += ['-i', src, '-ac', '1', '-ar', '16000', '-af', TRIM + ',apad=pad_dur=0.35', '-c:a', 'pcm_s16le', p]
        subprocess.run(cmd, check=True)
        d = dur(p)
        if d < 0.5: continue
        parts.append(p); total += d
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    af = ['-af', 'silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-45dB'] if os.environ.get('COMPRESS') else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst] + af + ['-t', str(target),
                    '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', out], check=True)
    print(out, round(dur(out), 2), 's from', len(parts), 'clips')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
