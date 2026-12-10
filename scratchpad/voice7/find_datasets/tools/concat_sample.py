"""Concatenate clips (in given order) with short gaps into one 16 kHz mono PCM16 wav, up to max_s seconds.
python -I concat_sample.py <out.wav> <max_s> <gap_s> clip1 clip2 ...   prints JSON: used clips, duration."""
import sys, subprocess, json, os, tempfile, wave
out, max_s, gap = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
clips = sys.argv[4:]
tmpd = tempfile.mkdtemp()
pcm = b''; used = []; sr = 16000
sil = b'\x00\x00' * int(sr * gap)
for i, c in enumerate(clips):
    t = os.path.join(tmpd, f'{i}.raw')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', c, '-ac', '1', '-ar', str(sr), '-f', 's16le', t], check=True)
    b = open(t, 'rb').read()
    if used and (len(pcm) + len(sil) + len(b)) / 2 / sr > max_s: break
    pcm += (sil if used else b'') + b; used.append(c)
w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm); w.close()
print(json.dumps({'out': out, 'dur': round(len(pcm) / 2 / sr, 2), 'n': len(used), 'clips': [os.path.basename(u) for u in used]}))
