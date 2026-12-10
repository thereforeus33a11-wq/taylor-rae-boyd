"""python3 -I cutkey.py <key out.json> id=src:start:dur [...]  -> 16 kHz mono samples/<id>.wav + samples/<id>_orig.<ext>"""
import subprocess, json, shutil, os, sys
key = {}
for a in sys.argv[2:]:
    i, rest = a.split('=', 1); src, st, du = rest.rsplit(':', 2)
    out = f'samples/{i}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', st, '-t', du, '-i', src, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le',
                    '-af', 'afade=t=in:d=0.05,areverse,afade=t=in:d=0.05,areverse', out], check=True)
    shutil.copy(src, f'samples/{i}_orig{os.path.splitext(src)[1]}'); key[i] = {'wav': os.path.abspath(out)}
json.dump(key, open(sys.argv[1], 'w'), indent=1)
print(list(key))
