"""Zip check for the layered-body update. Based on update_zips/zipcheck_update.py. The rig reference is the
built body2d rig (body2d/app/rig): every rig file in the zip must match it byte for byte, every file rig.js asks for
must be present (legacy plates, mouths and eyes, plus the layers atlas, face sprites and faceBase plates), and the
atlas, face sprite and faceBase md5s written in rig.json must match the shipped files. Also checks the doc pin,
icons, forbidden paths, set-aside content, key-like text, sameness with live, and model names in user-facing files
and INSTALL.md. Reads only; prints a JSON report.
usage: python3 -I zipcheck_body2d.py ZIPDIR XDIR_SLIM XDIR_FULL"""
import hashlib, json, os, re, sys, zipfile

ZIPDIR, XS, XF = sys.argv[1:4]
SP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
LIVE = '/home/user/kyoko-agent/taylor/live'
RIG_REF = SP + '/body2d/app/rig'
ICONS_HIM = SP + '/fly_closed/rig/icons'
SOFT_BODY = SP + '/fly_closed/rig/rig/body.jpg'
HER_RIG = SP + '/phone_swap/set_aside_live/her_rig'
SET_ASIDE = SP + '/phone_swap/set_aside_live'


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

rep = {'zips': {}}
for zname, xdir in (('taylor-live.zip', XS), ('taylor-live-full.zip', XF)):
    zp = os.path.join(ZIPDIR, zname)
    z = zipfile.ZipFile(zp)
    r = {'bytes': os.path.getsize(zp), 'sha256': sha(zp), 'entries': len(z.namelist()), 'testzip': z.testzip()}
    names = z.namelist()
    r['tops'] = sorted({n.split('/')[0] for n in names})
    root = os.path.join(xdir, 'taylor-live')
    files = tree(root)
    r['files'] = len(files)
    # 1. doc
    doc = os.path.join(root, 'persona/Taylor_ID.txt')
    r['doc_sha'] = sha(doc)
    r['doc_bytes'] = os.path.getsize(doc)
    r['doc_sha_matches_config'] = r['doc_sha'] == want_sha
    zcfg = open(os.path.join(root, 'js/config.js'), encoding='utf-8').read()
    r['zip_config_pins'] = re.search(r"expectedSha256:\s*'([0-9a-f]{64})'", zcfg).group(1) == r['doc_sha']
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
    # every image rig.js asks for (plates + _open, eye states + _open, closed, mouths, body, irises, hair_front, weights)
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
    # 3. icons
    r['icons_are_his'] = all(sha(os.path.join(root, n)) == sha(os.path.join(ICONS_HIM, n)) for n in ('icon-192.png', 'icon-512.png'))
    # 4. forbidden paths
    forb = []
    for k in files:
        low = k.lower()
        if (os.path.basename(k) == 'venice_key.txt' or low.startswith('data/') or 'set_aside' in low or '/archive/' in '/' + low
                or 'af_taylor' in low or low.startswith('persona/archive') or low.endswith('.pyc') or '__pycache__' in low
                or low.endswith('taylor.onnx') or low.endswith('taylor.onnx.json') or 'her_rig' in low or low.endswith('.log')
                or 'canon' in os.path.basename(low) or 'app_check' in low or 'placeholder' in low):
            forb.append(k)
    r['forbidden_paths'] = forb
    r['data_entries'] = [n for n in names if n.startswith('taylor-live/data/')]
    # 5. any shipped file byte-identical to something that must not ship
    r['banned_content'] = sorted('%s == %s' % (k, bad[sha(v)]) for k, v in files.items() if sha(v) in bad)
    # 6. key-looking text anywhere
    keyish = []
    for k, v in files.items():
        if os.path.getsize(v) > 5_000_000:
            continue
        b = open(v, 'rb').read()
        for pat in (rb'Bearer [A-Za-z0-9_\-]{20,}', rb'VENICE[_-]?(?:API[_-]?)?KEY\s*=\s*["\']?[A-Za-z0-9_\-]{20,}', rb'\bsk-[A-Za-z0-9]{20,}'):
            if re.search(pat, b):
                keyish.append(k)
    r['key_like_text'] = sorted(set(keyish))
    # 7. every shipped file is byte-identical to live
    r['differs_from_live'] = sorted(k for k, v in files.items() if not os.path.isfile(os.path.join(LIVE, k)) or sha(v) != sha(os.path.join(LIVE, k)))
    r['voice_am_puck'] = 'vendor/kokoro/voices/am_puck.bin' in files
    r['fetched_present'] = sorted(f for f in FETCHED if f in files)
    # 8. no model names in what the owner reads (README, the page, the manifest, styles)
    MODEL_RE = re.compile(r'(?i)llama|qwen|mistral|deepseek|dolphin|hermes|\bgpt|claude|gemini|gemma|uncensored|\bopus\b|sonnet|haiku|anthropic|openai|grok|\bglm\b|glm-|kimi|heretic|olafangensan|role-play|e2ee-|venice-')
    uf = [k for k in files if k in ('README.md', 'index.html', 'manifest.webmanifest') or k.startswith('css/')]
    r['user_facing_scanned'] = sorted(uf)
    r['model_names_user_facing'] = sorted('%s: %s' % (k, m.group(0)) for k in uf for m in MODEL_RE.finditer(open(files[k], encoding='utf-8', errors='replace').read()))
    r['venice_key_file'] = any(os.path.basename(k) == 'venice_key.txt' for k in files)
    rep['zips'][zname] = r
    rep.setdefault('_files', {})[zname] = sorted(files)

s, f = rep['_files']['taylor-live.zip'], rep['_files']['taylor-live-full.zip']
rep['full_minus_slim'] = sorted(set(f) - set(s))
rep['slim_minus_full'] = sorted(set(s) - set(f))
rep['full_minus_slim_equals_FETCHED'] = set(f) - set(s) == FETCHED
# what live has that the full zip leaves out (expected: data/, persona/archive, __pycache__, test clips, voice-cands)
lt = tree(LIVE)
rep['live_not_in_full'] = sorted(k for k in lt if k not in set(f))
del rep['_files']
rep['config_expected_sha'] = want_sha
inst = os.path.join(ZIPDIR, 'INSTALL.md')
if os.path.isfile(inst):
    t = open(inst, encoding='utf-8').read()
    MR = re.compile(r'(?i)llama|qwen|mistral|deepseek|dolphin|hermes|\bgpt|claude|gemini|gemma|uncensored|\bopus\b|sonnet|haiku|anthropic|openai|grok|\bglm\b|glm-|kimi|heretic|olafangensan|role-play|e2ee-|venice-|cb07da2d|abacf999')
    rep['install_md_model_names'] = sorted({m.group(0) for m in MR.finditer(t)})
print(json.dumps(rep, indent=1))
