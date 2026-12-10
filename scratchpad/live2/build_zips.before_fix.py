"""Build taylor-live.zip (slim: no engine files setup.py fetches) and taylor-live-full.zip (with them), the same
shape as before: one top folder taylor-live/, an empty data/ entry, no key, no data files, no canon pack, no old
persona archive, no test clips. Writes into OUT; the caller verifies and copies them into place."""
import hashlib, os, re, sys, zipfile

LIVE = '/home/user/kyoko-agent/taylor/live'
OUT = sys.argv[1]
TOP = 'taylor-live'

# the engine files setup.py downloads (slim leaves them out)
setup_src = open(os.path.join(LIVE, 'setup.py'), encoding='utf-8').read()
FETCHED = set(re.findall(r"\('(vendor/[^']+)',", setup_src))
assert len(FETCHED) == 7, FETCHED

SKIP_DIRS = {'data', '__pycache__', 'node_modules', '.git', 'tests/clips', 'persona/archive'}
SKIP_FILES = {'venice_key.txt', 'tests/voice-cands.html'}
SKIP_RE = re.compile(r'(\.pyc|\.orig|\.log|\.DS_Store|~)$')


def files():
    out = []
    for root, dirs, names in os.walk(LIVE):
        rel_root = os.path.relpath(root, LIVE)
        rel_root = '' if rel_root == '.' else rel_root
        dirs[:] = sorted(d for d in dirs if os.path.join(rel_root, d) not in SKIP_DIRS and d not in ('__pycache__', 'node_modules', '.git'))
        for n in sorted(names):
            rel = os.path.join(rel_root, n) if rel_root else n
            if rel in SKIP_FILES or SKIP_RE.search(n) or 'canon' in n.lower():
                continue
            out.append(rel)
    return out


def build(path, full):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(zipfile.ZipInfo(TOP + '/data/'), b'')
        for rel in files():
            if not full and rel in FETCHED:
                continue
            z.write(os.path.join(LIVE, rel), TOP + '/' + rel)


os.makedirs(OUT, exist_ok=True)
build(os.path.join(OUT, 'taylor-live.zip'), full=False)
build(os.path.join(OUT, 'taylor-live-full.zip'), full=True)
for n in ('taylor-live.zip', 'taylor-live-full.zip'):
    p = os.path.join(OUT, n)
    print(n, os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest())
