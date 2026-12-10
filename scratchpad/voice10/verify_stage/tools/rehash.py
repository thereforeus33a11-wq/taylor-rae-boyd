"""Re-hash every locally available file referenced in the voice10 pack provenance chain. Prints counts and mismatches only."""
import hashlib, json, os, sys
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V = S + '/voice10'
def h(p):
    x = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): x.update(b)
    return x.hexdigest()
res = {'ok': 0, 'bad': [], 'missing': []}
def chk(label, path, want):
    if not os.path.exists(path):
        res['missing'].append((label, path)); return
    got = h(path)
    if got == want: res['ok'] += 1
    else: res['bad'].append((label, path, want[:16], got[:16]))
P = json.load(open(V + '/listen/PROVENANCE.json'))
# 1 pack files
for f in P['files']:
    chk('pack_file', V + '/listen/' + f['file'], f['sha256'])
# 2 comparison copies: both the listen copy and the origin
for name, c in P['comparison_files'].items():
    chk('comparison_listen', V + '/listen/' + name, c['sha256'])
    chk('comparison_origin', c['copied_from'], c['sha256'])
# 3 her reference clips (local round 9 refs)
for setn, s in P['segments_used'].items():
    if isinstance(s, dict) and 'clips' in s:
        for c in s['clips']:
            p = S + '/voice9/data/refs/' + c['ref_id'] + '.wav'
            chk('her_ref_' + setn, p, c['sha256_clean_clip'])
            if c.get('sha256_now') != c['sha256_clean_clip']: res['bad'].append(('ref_now_vs_clean', c['ref_id'], '', ''))
# 4 her refs vs round 9 manifest
m9 = json.load(open(S + '/voice9/data/manifest.json'))
def find_refs(o, acc):
    if isinstance(o, dict):
        if 'sha256' in o and any(isinstance(v, str) and 'v9r_' in v for v in o.values()):
            acc.append(o)
        for v in o.values(): find_refs(v, acc)
    elif isinstance(o, list):
        for v in o: find_refs(v, acc)
acc = []; find_refs(m9, acc)
m9map = {}
for o in acc:
    rid = next((v for v in o.values() if isinstance(v, str) and 'v9r_' in v), None)
    rid = os.path.basename(rid).replace('.wav', '') if rid else rid
    m9map[rid] = o['sha256']
for setn, s in P['segments_used'].items():
    if isinstance(s, dict) and 'clips' in s:
        for c in s['clips']:
            if c['ref_id'] in m9map:
                if m9map[c['ref_id']] == c['sha256_clean_clip']: res['ok'] += 1
                else: res['bad'].append(('ref_vs_r9_manifest', c['ref_id'], m9map[c['ref_id']][:16], c['sha256_clean_clip'][:16]))
            else: res['missing'].append(('ref_in_r9_manifest', c['ref_id']))
# 5 partner licence/meta files
pm = V + '/partner/vctk_meta/'
for k, v in P['partner']['licence_files_sha256'].items(): chk('partner_licence', pm + k, v)
fs = P['partner']['files_sha256']
chk('speaker_info', pm + 'speaker-info.txt', fs['speaker_info_sha256'])
chk('update_txt', pm + 'update.txt', fs['update_txt_sha256'])
# 6 judged input wavs (pack report) and per-line file_judged
pr = json.load(open(V + '/pack_work/pack_report.json'))
for name, f in pr['files'].items():
    for i in f.get('inputs_in_order', []) or []:
        chk('pack_input_' + name, i['file'], i['sha256'])
    if f.get('sha256'): chk('pack_report_out', V + '/listen/' + name, f['sha256'])
# 7 judge local_sha.txt
for line in open(V + '/judge/local_sha.txt'):
    if not line.strip(): continue
    sh, rel = line.split(None, 1); rel = rel.strip()
    p = rel if rel.startswith('/') else V + '/' + rel
    chk('judge_local_sha', p, sh)
# 8 voices_in_pack file_judged must be in judge/local_sha
js = {}
for line in open(V + '/judge/local_sha.txt'):
    if line.strip():
        sh, rel = line.split(None, 1); js[V + '/' + rel.strip()] = sh
for name, v in P['voices_in_pack'].items():
    for ln in v['lines']:
        fj = ln['file_judged']
        if fj not in js: res['missing'].append(('file_judged_not_in_judge_sha', fj))
        else: chk('file_judged', fj, js[fj])
# 9 partner reference clips vs local meter clips (only if same id)
pp = json.load(open(V + '/partner/PROVENANCE.json'))
for c in pp['partner_clips']['clips']:
    p = V + '/partner/meter_clips/' + c['id'] + '.wav'
    if os.path.exists(p): chk('partner_clip_local', p, c['sha256'])
print(json.dumps({'ok': res['ok'], 'bad': res['bad'], 'missing': res['missing']}, indent=1))
