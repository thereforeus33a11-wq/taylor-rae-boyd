"""Cut, join and loudness-normalise clips.
Usage: python -I cut.py <spec.json>
spec: list of {"out": path, "sr": int, "parts": [{"src": path, "start": s?, "end": s?}], "gap": 0.3}
Each part is cut (mono), given 15 ms fades, joined with silence gaps, then a single linear gain sets
integrated loudness to -20 LUFS. If the true peak would then pass -1.5 dBTP, the gain is capped there; when that
cap would leave the clip quieter than -21.5 LUFS, the full gain is applied and a fast peak limiter (ffmpeg alimiter,
ceiling -2 dBFS) catches the few peaks instead. No compression or EQ otherwise."""
import sys, json, subprocess, tempfile, os, re, hashlib
TARGET, TP = -20.0, -1.5
def run(c): return subprocess.run(c, check=True, capture_output=True, text=True)
def measure(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    j = json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1]); return float(j['input_i']), float(j['input_tp'])
for it in json.load(open(sys.argv[1])):
    sr, gap = it.get('sr', 44100), it.get('gap', 0.3)
    td = tempfile.mkdtemp(); lst = []
    for k, p in enumerate(it['parts']):
        o = os.path.join(td, f'p{k}.wav')
        c = ['ffmpeg', '-v', 'error', '-y']
        if 'start' in p: c += ['-ss', str(p['start'])]
        if 'end' in p: c += ['-to', str(p['end'])] if 'start' not in p else ['-t', str(round(p['end'] - p['start'], 3))]
        c += ['-i', p['src'], '-ac', '1', '-ar', str(sr), '-af', f"afade=t=in:d=0.015,areverse,afade=t=in:d=0.015,areverse", '-c:a', 'pcm_s16le', o]
        run(c); lst.append(o)
        if k < len(it['parts']) - 1:
            s = os.path.join(td, f's{k}.wav'); run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={sr}:cl=mono', '-t', str(gap), '-c:a', 'pcm_s16le', s]); lst.append(s)
    cat = os.path.join(td, 'cat.wav')
    if len(lst) == 1: os.rename(lst[0], cat)
    else:
        lf = os.path.join(td, 'l.txt'); open(lf, 'w').write(''.join(f"file '{x}'\n" for x in lst))
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lf, '-c:a', 'pcm_s16le', cat])
    i, tp = measure(cat)
    g = TARGET - i; lim = False
    if tp + g > TP:
        if TARGET - (tp + g - TP) < -21.5: lim = True
        else: g = TP - tp
    os.makedirs(os.path.dirname(it['out']), exist_ok=True)
    af = f'volume={g:.2f}dB' + (',aresample=192000,alimiter=limit=0.79:attack=2:release=40:level=disabled,aresample=' + str(sr) if lim else '')
    run(['ffmpeg', '-v', 'error', '-y', '-i', cat, '-af', af, '-ar', str(sr), '-ac', '1', '-c:a', 'pcm_s16le', it['out']])
    i2, tp2 = measure(it['out'])
    dur = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', it['out']]).stdout)
    h = hashlib.sha256(open(it['out'], 'rb').read()).hexdigest()
    print(json.dumps({'out': it['out'], 'dur': round(dur, 2), 'sr': sr, 'lufs': round(i2, 1), 'tp': round(tp2, 1), 'gain_db': round(g, 2), 'limiter': lim, 'sha256': h}))
    for x in os.listdir(td): os.remove(os.path.join(td, x))
    os.rmdir(td)
