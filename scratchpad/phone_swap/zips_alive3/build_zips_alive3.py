# Copy of scratchpad/live2/build_zips.py used for the alive3 zips (LIVE is the installed app, OUT is argv[1]).
# One change: the empty data/ entry is written as a directory with mode 0755. The original wrote it with mode 0600
# and no directory bit, so a fresh unzip made data/ a folder its owner can't enter (Termux runs as a normal user;
# an upgrade over an existing data/ was not affected, since unzip leaves an existing folder alone).
# Run: python3 -I build_zips_alive3.py ZIPDIR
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
# af_taylor.bin is the earlier Taylor's blended voice (unused by him); vendor/voice/taylor.onnx(.json) only ships when it
# is his (marked "subject": "taylor-him"), and the build refuses a voice file that isn't
SKIP_FILES = {'venice_key.txt', 'tests/voice-cands.html', 'vendor/kokoro/voices/af_taylor.bin'}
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
        d = zipfile.ZipInfo(TOP + '/data/')
        d.external_attr = (0o40755 << 16) | 0x10  # a directory, rwxr-xr-x (plus the MS-DOS directory flag)
        z.writestr(d, b'')
        for rel in files():
            if not full and rel in FETCHED:
                continue
            z.write(os.path.join(LIVE, rel), TOP + '/' + rel)


own = os.path.join(LIVE, 'vendor', 'voice', 'taylor.onnx.json')
if os.path.isfile(os.path.join(LIVE, 'vendor', 'voice', 'taylor.onnx')):
    import json
    assert os.path.isfile(own) and json.load(open(own, encoding='utf-8')).get('subject') == 'taylor-him', \
        'vendor/voice/taylor.onnx is not marked as his voice'
os.makedirs(OUT, exist_ok=True)
build(os.path.join(OUT, 'taylor-live.zip'), full=False)
build(os.path.join(OUT, 'taylor-live-full.zip'), full=True)
for n in ('taylor-live.zip', 'taylor-live-full.zip'):
    p = os.path.join(OUT, n)
    print(n, os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest())
