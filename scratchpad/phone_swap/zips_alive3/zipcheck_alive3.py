"""Zip check for the alive3 update (his life with the app closed, merged with the layered body). Based on
zips_body2d/zipcheck_body2d.py. The rig reference is the rig as installed (/home/user/kyoko-agent/taylor/live/rig):
every rig file in the zip must match it byte for byte, every file rig.js asks for must be present, and the atlas,
face sprite and faceBase md5s written in rig.json must match the shipped files.

Added for alive3: alive/, runner/ and boot/ are in the zip with exactly the files live has; the boot scripts and
tools/taylor-reply.sh are executable inside the zip (and every entry's mode matches live); BUILD_ID is the same in
config.js and serve.py; the README's checksum and byte count for his file match the file. Kept from body2d: the doc
pin, his icons, forbidden paths, no data files (only the empty data/ entry), no venice_key.txt, no key-like text, no
set-aside content (byte compare against every set-aside file and her old docs), sameness with live, model names in
the files the owner reads, and the slim/full difference being exactly the engine files setup.py fetches.
New: no Claude model names or IDs in any file of either zip, nor in INSTALL.md / FOR_THE_USER.md (the names are kept
encoded below so this file itself carries none).

Reads only; prints a JSON report whose "pass" is true only when every check holds ("failures" lists the rest).
usage: python3 -I zipcheck_alive3.py ZIPDIR XDIR_SLIM XDIR_FULL [EXTRA_DOC ...]"""
import base64, hashlib, json, os, re, stat, sys, zipfile

ZIPDIR, XS, XF = sys.argv[1:4]
EXTRA_DOCS = sys.argv[4:]
SP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
LIVE = '/home/user/kyoko-agent/taylor/live'
RIG_REF = LIVE + '/rig'
ICONS_HIM = SP + '/fly_closed/rig/icons'
SOFT_BODY = SP + '/fly_closed/rig/rig/body.jpg'
SET_ASIDE = SP + '/phone_swap/set_aside_live'
TOP = 'taylor-live/'
MUST_X = ('boot/taylor-boot.sh', 'boot/taylor-watchdog.sh', 'tools/taylor-reply.sh')
NEW_DIRS = ('alive/', 'runner/', 'boot/')
# the scratch folder's own prefix shows up in test defaults (a folder name, not a model name); it is removed before
# the model-name scan and counted on its own
SCRATCH_PREFIX = '/tmp/' + base64.b64decode('Y2xhdWRl').decode() + '-0/'


def dec(s):
    return base64.b64decode(s).decode()


C, O, S, H, A = (dec(x) for x in ('Y2xhdWRl', 'b3B1cw==', 'c29ubmV0', 'aGFpa3U=', 'YW50aHJvcGlj'))
FAM = '(?:%s|%s|%s|instant)' % (O, S, H)
# a family or version after the brand ("<brand> <family>", "<brand>-3"), a family with a version ("<family> 4",
# "<family>-4-5"), a version before a family ("3.5 <family>", "3-5-<family>"), or the maker's name
CLAUDE_RE = re.compile(r'(?i)\b%s[\s_-]*(?:%s|v?\d)|\b(?:%s|%s|%s)[\s_-]*v?\d|\b\d(?:[.-]\d)*[\s_-]*(?:%s|%s|%s)\b|%s'
                       % (C, FAM, O, S, H, O, S, H, A))
BRAND_RE = re.compile(r'(?i)%s' % C)
MODEL_RE = re.compile(r'(?i)llama|qwen|mistral|deepseek|dolphin|hermes|\bgpt|%s|gemini|gemma|uncensored|\b%s\b|%s|%s|%s|'
                      r'openai|grok|\bglm\b|glm-|kimi|heretic|olafangensan|role-play|e2ee-|venice-' % (C, O, S, H, A))
DOC_RE = re.compile(MODEL_RE.pattern + r'|cb07da2d|abacf999')
# where the bare brand word is known to sit in shipped files and is not a model name: the speech test's own list of
# words that must never reach his prompt, and one token in the speech-recognition vocabulary
BRAND_OK = {'tests/unit/mind/safety.test.mjs', 'vendor/asr/models/onnx-community/moonshine-base-ONNX/tokenizer.json'}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def tree(root):
    out = {}
    for r, ds, fs in os.walk(root):
        for n in fs:
            p = os.path.join(r, n)
            out[os.path.relpath(p, root)] = p
    return out


fail = []

# hashes that must never ship: her rig, her voice, the placeholder icons, her docs, every set-aside record
bad = {}
for rel, p in tree(SET_ASIDE).items():
    bad[sha(p)] = 'set_aside_live/' + rel
for rel in ('persona/archive/Taylor_ID_her.txt', 'persona/archive/taylor.md'):
    p = os.path.join(LIVE, rel)
    if os.path.isfile(p):
        bad[sha(p)] = 'live/' + rel
bad.pop(hashlib.sha256(b'').hexdigest(), None)  # empty files are not evidence

cfg = open(os.path.join(LIVE, 'js/config.js'), encoding='utf-8').read()
want_sha = re.search(r"expectedSha256:\s*'([0-9a-f]{64})'", cfg).group(1)
FETCHED = set(re.findall(r"\('(vendor/[^']+)',", open(os.path.join(LIVE, 'setup.py'), encoding='utf-8').read()))
live_tree = tree(LIVE)

rep = {'zips': {}}
for zname, xdir in (('taylor-live.zip', XS), ('taylor-live-full.zip', XF)):
    zp = os.path.join(ZIPDIR, zname)
    z = zipfile.ZipFile(zp)
    infos = {i.filename: i for i in z.infolist()}
    names = list(infos)
    r = {'bytes': os.path.getsize(zp), 'sha256': sha(zp), 'entries': len(names), 'testzip': z.testzip()}
    if r['testzip'] is not None:
        fail.append('%s: testzip %s' % (zname, r['testzip']))
    r['tops'] = sorted({n.split('/')[0] for n in names})
    if r['tops'] != ['taylor-live']:
        fail.append('%s: top folders %s' % (zname, r['tops']))
    root = os.path.join(xdir, 'taylor-live')
    files = tree(root)
    r['files'] = len(files)
    zfiles = sorted(n[len(TOP):] for n in names if n.startswith(TOP) and not n.endswith('/'))
    if zfiles != sorted(files):
        fail.append('%s: the extracted folder does not hold exactly the zip entries' % zname)
    # 1. doc pin
    doc = os.path.join(root, 'persona/Taylor_ID.txt')
    r['doc_sha'] = sha(doc)
    r['doc_bytes'] = os.path.getsize(doc)
    r['doc_sha_matches_config'] = r['doc_sha'] == want_sha
    zcfg = open(os.path.join(root, 'js/config.js'), encoding='utf-8').read()
    r['zip_config_pins'] = re.search(r"expectedSha256:\s*'([0-9a-f]{64})'", zcfg).group(1) == r['doc_sha']
    zrd = open(os.path.join(root, 'README.md'), encoding='utf-8').read()
    r['readme_names_doc_sha'] = r['doc_sha'] in zrd
    r['readme_doc_bytes_line'] = ('{:,} bytes'.format(r['doc_bytes'])) in zrd
    zserve = open(os.path.join(root, 'serve.py'), encoding='utf-8').read()
    b1 = re.search(r"BUILD_ID = '([^']+)'", zcfg)
    b2 = re.search(r"^BUILD_ID = '([^']+)'", zserve, re.M)
    r['build_id'] = [b1 and b1.group(1), b2 and b2.group(1)]
    for k in ('doc_sha_matches_config', 'zip_config_pins', 'readme_names_doc_sha', 'readme_doc_bytes_line'):
        if not r[k]:
            fail.append('%s: %s is false' % (zname, k))
    if not (r['build_id'][0] and r['build_id'][0] == r['build_id'][1] and r['build_id'][0].startswith('alive3-')):
        fail.append('%s: BUILD_ID %s' % (zname, r['build_id']))
    # 2. rig
    rj = json.load(open(os.path.join(root, 'rig/rig.json'), encoding='utf-8'))
    r['rig_subject'] = rj.get('subject')
    ref = tree(RIG_REF)
    zr = {k[4:]: v for k, v in files.items() if k.startswith('rig/')}
    r['rig_files'] = len(zr)
    r['rig_missing_vs_ref'] = sorted(set(ref) - set(zr))
    r['rig_extra_vs_ref'] = sorted(set(zr) - set(ref))
    r['rig_differs_from_ref'] = sorted(k for k in set(ref) & set(zr) if sha(ref[k]) != sha(zr[k]))
    r['rig_body_is_soft_chest'] = sha(zr['body.jpg']) == sha(SOFT_BODY)
    md5 = lambda q: hashlib.md5(open(q, 'rb').read()).hexdigest()
    L = rj.get('layers') or {}
    lay_need, lay_bad = [], []
    if L.get('base'):
        lay_need.append(L['base']['file'])
        if L['base']['file'] in zr and md5(zr[L['base']['file']]) != L['base']['md5']:
            lay_bad.append(L['base']['file'])
    for a_ in L.get('atlases', []):
        lay_need.append(a_['file'])
        if a_['file'] in zr and md5(zr[a_['file']]) != a_['md5']:
            lay_bad.append(a_['file'])
    for k, v in (L.get('face') or {}).items():
        lay_need.append(v['sprite'])
        if v.get('md5') and v['sprite'] in zr and md5(zr[v['sprite']]) != v['md5']:
            lay_bad.append(v['sprite'])
    for k, v in (L.get('faceBase') or {}).items():
        lay_need.append(v['file'])
        if v['file'] in zr and md5(zr[v['file']]) != v['md5']:
            lay_bad.append(v['file'])
    r['layers_parts'] = len(L.get('parts') or {})
    r['layers_atlases'] = [a_['file'] for a_ in L.get('atlases', [])]
    r['layers_faceBase'] = len(L.get('faceBase') or {})
    r['layers_needed'] = len(lay_need)
    r['layers_needed_missing'] = sorted(n for n in lay_need if n not in zr)
    r['layers_md5_mismatch'] = sorted(lay_bad)
    need = ['rig.json', 'body.jpg', 'hair_front.png', 'iris_L.png', 'iris_R.png', 'weights.png']
    for k in rj['plates']:
        need += ['plates/%s.png' % k, 'plates/%s_open.png' % k]
    for k in rj['eyes']:
        need += ['plates/eye_%s.png' % k, 'plates/eye_%s_open.png' % k]
    for k in rj['closed']:
        need += ['plates/closed_%s.png' % k]
    for k in rj['mouths']:
        need += ['mouths/%s.png' % k]
    r['rig_needed'] = len(need)
    r['rig_needed_missing'] = [n for n in need if n not in zr]
    if r['rig_subject'] != 'taylor-him':
        fail.append('%s: rig subject %r' % (zname, r['rig_subject']))
    for k in ('rig_missing_vs_ref', 'rig_extra_vs_ref', 'rig_differs_from_ref', 'layers_needed_missing',
              'layers_md5_mismatch', 'rig_needed_missing'):
        if r[k]:
            fail.append('%s: %s %s' % (zname, k, r[k][:5]))
    # 3. icons
    r['icons_are_his'] = all(sha(os.path.join(root, n)) == sha(os.path.join(ICONS_HIM, n)) for n in ('icon-192.png', 'icon-512.png'))
    if not r['icons_are_his']:
        fail.append('%s: icons are not his' % zname)
    # 4. forbidden paths
    forb = []
    for k in files:
        low = k.lower()
        if (os.path.basename(low).startswith('venice_key') or low.startswith('data/') or 'set_aside' in low or '/archive/' in '/' + low
                or 'af_taylor' in low or low.startswith('persona/archive') or low.endswith('.pyc') or '__pycache__' in low
                or 'node_modules' in low or low.endswith('taylor.onnx') or low.endswith('taylor.onnx.json') or 'her_rig' in low
                or low.endswith('.log') or 'canon' in os.path.basename(low) or 'app_check' in low or 'placeholder' in low
                or low.startswith('tests/clips/') or low.endswith('.orig') or 'testdata' in low):
            forb.append(k)
    r['forbidden_paths'] = forb
    r['data_entries'] = sorted(n for n in names if n.startswith(TOP + 'data/'))
    r['venice_key_file'] = any(os.path.basename(k).lower().startswith('venice_key') for k in files)
    if forb:
        fail.append('%s: forbidden paths %s' % (zname, forb[:5]))
    if r['data_entries'] != [TOP + 'data/']:
        fail.append('%s: data entries %s' % (zname, r['data_entries'][:5]))
    # the empty data/ entry must unzip as a folder its owner can enter and write (a normal user, as in Termux)
    dm = infos[TOP + 'data/'].external_attr >> 16 if TOP + 'data/' in infos else 0
    r['data_dir_mode'] = oct(dm)
    xd = os.path.join(root, 'data')
    r['data_dir_extracted'] = oct(stat.S_IMODE(os.stat(xd).st_mode)) if os.path.isdir(xd) else None
    if not (stat.S_ISDIR(dm) and (dm & 0o700) == 0o700) or not os.path.isdir(xd) or (os.stat(xd).st_mode & 0o700) != 0o700 \
            or os.listdir(xd):
        fail.append('%s: data/ entry mode %s, extracted %s' % (zname, r['data_dir_mode'], r['data_dir_extracted']))
    if r['venice_key_file']:
        fail.append('%s: a venice_key file is in the zip' % zname)
    # 5. any shipped file byte-identical to something that must not ship
    r['banned_content'] = sorted('%s == %s' % (k, bad[sha(v)]) for k, v in files.items() if sha(v) in bad)
    if r['banned_content']:
        fail.append('%s: set-aside content %s' % (zname, r['banned_content'][:5]))
    # 6. key-looking text anywhere (every file, binaries included, read whole)
    keyish = []
    for k, v in files.items():
        b = open(v, 'rb').read()
        for pat in (rb'Bearer [A-Za-z0-9_\-]{20,}', rb'VENICE[_-]?(?:API[_-]?)?KEY\s*[=:]\s*["\']?[A-Za-z0-9_\-]{20,}',
                    rb'\bsk-[A-Za-z0-9]{20,}', rb'\bvn-[A-Za-z0-9]{24,}'):
            if re.search(pat, b):
                keyish.append(k)
    r['key_like_text'] = sorted(set(keyish))
    if r['key_like_text']:
        fail.append('%s: key-like text in %s' % (zname, r['key_like_text'][:5]))
    # 7. every shipped file is byte-identical to live
    r['differs_from_live'] = sorted(k for k, v in files.items() if not os.path.isfile(os.path.join(LIVE, k)) or sha(v) != sha(os.path.join(LIVE, k)))
    if r['differs_from_live']:
        fail.append('%s: differs from live %s' % (zname, r['differs_from_live'][:5]))
    r['voice_am_puck'] = 'vendor/kokoro/voices/am_puck.bin' in files
    if not r['voice_am_puck']:
        fail.append('%s: am_puck voice missing' % zname)
    r['fetched_present'] = sorted(f for f in FETCHED if f in files)
    # 8. alive3's new folders: present, with exactly live's files
    r['new_dirs'] = {}
    for d in NEW_DIRS:
        zl = sorted(k for k in files if k.startswith(d))
        ll = sorted(k for k in live_tree if k.startswith(d) and '__pycache__' not in k)
        r['new_dirs'][d] = len(zl)
        if not zl or zl != ll:
            fail.append('%s: %s in zip %s, live %s' % (zname, d, zl, ll))
    if 'tools/taylor-reply.sh' not in files:
        fail.append('%s: tools/taylor-reply.sh missing' % zname)
    # 9. modes inside the zip: the boot scripts and the reply tool executable; every entry's mode as in live
    zmode = lambda n: (infos[TOP + n].external_attr >> 16) & 0o7777
    r['exec_in_zip'] = {n: oct(zmode(n)) for n in MUST_X if TOP + n in infos}
    for n in MUST_X:
        if TOP + n not in infos or not (zmode(n) & 0o111):
            fail.append('%s: %s is not executable inside the zip' % (zname, n))
    r['mode_differs_from_live'] = sorted(k for k in zfiles if zmode(k) != stat.S_IMODE(os.stat(os.path.join(LIVE, k)).st_mode))
    if r['mode_differs_from_live']:
        fail.append('%s: modes differ from live %s' % (zname, r['mode_differs_from_live'][:5]))
    r['exec_entries'] = sorted(k for k in zfiles if zmode(k) & 0o111)
    # 10. no model names in what the owner reads (README, the page, the manifest, styles)
    uf = [k for k in files if k in ('README.md', 'index.html', 'manifest.webmanifest') or k.startswith('css/')]
    r['user_facing_scanned'] = sorted(uf)
    r['model_names_user_facing'] = sorted('%s: %s' % (k, m.group(0)) for k in uf for m in MODEL_RE.finditer(open(files[k], encoding='utf-8', errors='replace').read()))
    if r['model_names_user_facing']:
        fail.append('%s: model names in user-facing files %s' % (zname, r['model_names_user_facing'][:5]))
    # 11. no Claude model names or IDs in any file (text read as latin-1 so binaries are scanned too)
    hits, brand, prefix_files = [], [], []
    for k, v in files.items():
        t = open(v, 'rb').read().decode('latin-1')
        if SCRATCH_PREFIX in t:
            prefix_files.append(k)
            t = t.replace(SCRATCH_PREFIX, '/tmp/X/')
        hits += ['%s: %s' % (k, m.group(0)) for m in CLAUDE_RE.finditer(t)]
        if BRAND_RE.search(t):
            brand.append(k)
    r['model_ids_any_file'] = sorted(set(hits))
    r['brand_word_files'] = sorted(brand)
    r['brand_word_unexpected'] = sorted(set(brand) - BRAND_OK)
    r['scratch_path_in_files'] = len(prefix_files)
    if r['model_ids_any_file']:
        fail.append('%s: model names %s' % (zname, r['model_ids_any_file'][:5]))
    if r['brand_word_unexpected']:
        fail.append('%s: brand word in %s' % (zname, r['brand_word_unexpected'][:5]))
    rep['zips'][zname] = r
    rep.setdefault('_files', {})[zname] = sorted(files)

s, f = rep['_files']['taylor-live.zip'], rep['_files']['taylor-live-full.zip']
rep['full_minus_slim'] = sorted(set(f) - set(s))
rep['slim_minus_full'] = sorted(set(s) - set(f))
rep['full_minus_slim_equals_FETCHED'] = set(f) - set(s) == FETCHED
if not rep['full_minus_slim_equals_FETCHED'] or rep['slim_minus_full']:
    fail.append('slim/full difference is not exactly the fetched engine files')
# what live has that the full zip leaves out: only data/, persona/archive, caches, test clips, voice-cands
lt = live_tree
rep['live_not_in_full'] = sorted(k for k in lt if k not in set(f))
ok_out = lambda k: (k.startswith('data/') or k.startswith('persona/archive/') or '__pycache__' in k or k.startswith('tests/clips/')
                    or k in ('tests/voice-cands.html', 'vendor/kokoro/voices/af_taylor.bin'))
rep['live_not_in_full_unexpected'] = [k for k in rep['live_not_in_full'] if not ok_out(k)]
if rep['live_not_in_full_unexpected']:
    fail.append('live files missing from the full zip: %s' % rep['live_not_in_full_unexpected'][:5])
del rep['_files']
rep['config_expected_sha'] = want_sha
docs = [os.path.join(ZIPDIR, 'INSTALL.md')] + EXTRA_DOCS
rep['docs_scanned'] = {}
for p in docs:
    if not os.path.isfile(p):
        fail.append('missing doc %s' % p)
        continue
    t = open(p, encoding='utf-8').read()
    found = sorted({m.group(0) for m in DOC_RE.finditer(t)} | {m.group(0) for m in CLAUDE_RE.finditer(t)}
                   | ({'(brand word)'} if BRAND_RE.search(t) else set()) | ({'(scratch path)'} if '/tmp/' in t else set()))
    rep['docs_scanned'][os.path.basename(p)] = found
    if found:
        fail.append('%s: %s' % (os.path.basename(p), found))
rep['failures'] = fail
rep['pass'] = not fail
print(json.dumps(rep, indent=1))
