"""Zip every text file (code, notes, logs, data) of the workspace into standalone zips <= 9.5 MB, plus a listing of EVERY file."""
import os, zipfile, csv, json
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
T = '/home/user/kyoko-agent/taylor'
OUT = f'{S}/drive_pkg/upload/06'; os.makedirs(OUT, exist_ok=True)
TXT = ('.py', '.js', '.mjs', '.sh', '.md', '.json', '.jsonl', '.tsv', '.txt', '.log', '.kt', '.html', '.css', '.csv', '.yaml', '.yml',
       '.webmanifest', '.patch', '.out', '.toml', '.cfg', '.ini', '.xml', '.svg')
SKIP = {'venv', 'node_modules', '__pycache__', '.git', 'kk', 'mp_dl', 'unzipped', 'setuptest', 'drive_pkg', 'site-packages'}
rows, files = [], []
for top, label in ((S, 'workspace'), (T, 'project')):
    for root, dirs, fs in os.walk(top):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.endswith('-env'))
        for f in sorted(fs):
            p = os.path.join(root, f)
            try: sz = os.path.getsize(p)
            except OSError: continue
            rel = f'{label}/' + os.path.relpath(p, top)
            if 'cb07da2d' in p: continue
            low = f.lower()
            secret = ('key' in low and low.endswith('.txt')) or low in ('.env',) or 'rp_key' in low
            up = low.endswith(TXT) and sz < 9e6 and not secret
            rows.append((rel, sz, 'in code/notes zips' if up else ''))
            if up: files.append((p, rel, sz))
i, z, n = 0, None, 0
def newzip():
    global i, z, n
    if z: z.close(); print(zn(), round(os.path.getsize(zn()) / 1e6, 1), 'MB', n)
    i += 1; n = 0; z = zipfile.ZipFile(zn(), 'w', zipfile.ZIP_DEFLATED, compresslevel=9)
def zn(): return f'{OUT}/code_notes_logs_part{i:02d}.zip'
newzip()
for p, rel, sz in files:
    z.fp.flush()
    if n and os.path.getsize(zn()) + sz > 9.4e6: newzip()
    z.write(p, rel); n += 1
z.close(); print(zn(), round(os.path.getsize(zn()) / 1e6, 1), 'MB', n)
with zipfile.ZipFile(f'{OUT}/LIST_OF_EVERY_FILE.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    import io
    b = io.StringIO(); w = csv.writer(b, delimiter='\t'); w.writerow(['path', 'bytes', 'uploaded'])
    w.writerows(rows); z.writestr('LIST_OF_EVERY_FILE.tsv', b.getvalue())
print('listed', len(rows), 'files;', sum(r[1] for r in rows) / 1e9, 'GB; text files zipped', len(files))
