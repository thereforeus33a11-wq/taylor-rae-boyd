"""Pack work folders into upload-sized zip parts for the user's Drive.
usage: pack.py <area-name> <part_MB> <outdir> <src1> [src2 ...]
Excludes: Python venvs and *-env dirs, node_modules, __pycache__, downloaded model weights, large regenerable arrays (.npy/.pkl/.npz
over 5 MB), third-party package dumps, and anything with cb07da2d in its path. Writes <area>_partNN.zip and <area>_manifest.tsv."""
import os, sys, zipfile, csv
area, part_mb, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
srcs = sys.argv[4:]
SKIP_DIRS = {'venv', 'node_modules', '__pycache__', '.git', 'hf', 'uvcache'}
WEIGHTS = ('.onnx', '.pt', '.pth', '.safetensors', '.ckpt', '.bin.tmp', '.gguf')
ARRAYS = ('.npy', '.pkl', '.npz')
STORE = ('.png', '.jpg', '.jpeg', '.webp', '.wav', '.mp3', '.ogg', '.zip', '.tgz', '.gz', '.xz', '.mp4')
files, excl = [], []
for src in srcs:
    base = os.path.dirname(src.rstrip('/'))
    for root, dirs, fs in os.walk(src):
        keep = []
        for d in dirs:
            if d in SKIP_DIRS or d.endswith('-env'): excl.append((os.path.join(root, d), 'dir', 'virtual env / cache / third-party'))
            else: keep.append(d)
        dirs[:] = sorted(keep)
        for f in sorted(fs):
            p = os.path.join(root, f); low = f.lower()
            try: sz = os.path.getsize(p)
            except OSError: continue
            if 'cb07da2d' in p: excl.append((p, sz, 'the image the user said never to use')); continue
            if low.endswith(WEIGHTS): excl.append((p, sz, 'downloaded model weights')); continue
            if low.endswith(ARRAYS) and sz > 5e6: excl.append((p, sz, 'large regenerable array')); continue
            if 'key' in low and low.endswith('.txt'): excl.append((p, sz, 'possible secret')); continue
            files.append((p, os.path.relpath(p, base), sz))
os.makedirs(out, exist_ok=True)
lim = part_mb * 1e6; parts = []; cur = []; tot = 0
for f in files:
    if cur and tot + f[2] > lim: parts.append(cur); cur, tot = [], 0
    cur.append(f); tot += f[2]
if cur: parts.append(cur)
with open(f'{out}/{area}_manifest.tsv', 'w', newline='') as mf:
    w = csv.writer(mf, delimiter='\t'); w.writerow(['part', 'path_in_zip', 'bytes'])
    for i, part in enumerate(parts, 1):
        zn = f'{out}/{area}_part{i:02d}.zip'
        with zipfile.ZipFile(zn, 'w', allowZip64=True) as z:
            for p, arc, sz in part:
                ct = zipfile.ZIP_STORED if p.lower().endswith(STORE) else zipfile.ZIP_DEFLATED
                z.write(p, arc, compress_type=ct); w.writerow([i, arc, sz])
        print(zn, round(os.path.getsize(zn) / 1e6), 'MB', len(part), 'files', flush=True)
with open(f'{out}/{area}_excluded.tsv', 'w', newline='') as ef:
    w = csv.writer(ef, delimiter='\t'); w.writerow(['path', 'bytes', 'reason'])
    for e in excl: w.writerow(e)
print('DONE', area, len(files), 'files in', len(parts), 'parts;', len(excl), 'excluded')
