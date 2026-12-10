"""Calibration-set provenance: one row per file (id, group, label evidence, licence, source, sha256).
Usage: python -I provenance.py manifest.json out.json"""
import sys, json, os, hashlib, glob

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
M = S + '/voice8/meter'
man = json.load(open(sys.argv[1]))
known = {}
for j in glob.glob(M + '/data/vctk/vctk_*.json'):
    d = json.load(open(j))
    for fn, o in d['outputs'].items():
        known[M + '/data/vctk/' + fn] = {'sha256': o['sha256'], 'licence': d['licence'], 'licence_url': d['licence_url'],
                                         'licence_quote': d['licence_quote'], 'source': d['official'] + ' via ' + d['mirror'],
                                         'retrieved': d['retrieved'], 'speaker_age': d['age']}
for j in glob.glob(M + '/data/globe/globe_*.json'):
    d = json.load(open(j)); o = d['output']
    known[M + '/data/globe/' + o['file']] = {'sha256': o['sha256'], 'licence': d['licence'], 'licence_url': d['licence_url'],
                                             'licence_quote': d['licence_quote'], 'source': d['url'], 'retrieved': d['retrieved'],
                                             'speaker_age_band': d['labels']['age'][0]}


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


rows = []
for r in man:
    p = r['file']
    row = {k: r[k] for k in ('file', 'id', 'group', 'evidence') if k in r}
    if 'age' in r:
        row['age'] = r['age']
    row.update(known.get(p, {}))
    if os.path.exists(p):
        row['sha256'] = sha(p)
        row['on_disk'] = True
    else:
        row['on_disk'] = False  # deleted after measuring to free disk; re-fetch from the source if needed
    if '/find_globe/' in p:
        row.setdefault('licence', 'CC0-1.0 (GLOBE_V2 / Mozilla Common Voice)')
        row.setdefault('source', 'https://huggingface.co/datasets/MushanW/GLOBE_V2 (cut in voice7/find_globe)')
    if '/find_librivox/' in p:
        row.setdefault('licence', 'public domain (LibriVox), see voice7/SOURCES.json')
    if '/listen/' in p:
        row.setdefault('source', 'round-7 voice built in voice7 (see voice3/DECISION5.md)')
    rows.append(row)
json.dump(rows, open(sys.argv[2], 'w'), indent=0)
print(len(rows), 'rows;', sum(not r['on_disk'] for r in rows), 'not on disk')
