"""Build the calibration manifest: one row per file with identity, group and label evidence."""
import json, os, glob, sys
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V7 = S + '/voice7'; M = S + '/voice8/meter'
rows = []
def add(path, ident, group, evidence, **kw):
    if os.path.exists(path): rows.append({'file': path, 'id': ident, 'group': group, 'evidence': evidence, **kw})
# 1. the user's verdict: round-7 voices ("Those are old lady voices")
U = 'user verdict 2026-12-05: "Those are old lady voices"'
for L, stem in (('A', 'A_gmod2-mod_voxcpm2'), ('B', 'B_mixmod-blend-mod_chatterbox'), ('C', 'C_mixmod-blend-mod_ming')):
    for p in sorted(glob.glob(f'{V7}/listen/{stem}_*.wav')):
        add(p, f'r7_{L}', 'neg_user', U)
# 2. their source speakers (treated as old per task brief)
SRC = 'source of a round-7 voice the user called old'
for p in [f'{V7}/find_globe/samples/S_002191.wav'] + [f'{V7}/shortlist/refs/globe_S_002191/{n}.wav' for n in ('ref', 'ref_v2_enhanced', 'emo_3_lively')]:
    add(p, 'src_globe_S_002191', 'neg_src', SRC + ' (GLOBE label thirties)')
for p in [f'{V7}/find_librivox/samples/{n}.wav' for n in ('lv_hester', 'lv_hester2')] + [f'{V7}/shortlist/refs/lv_hester/{n}.wav' for n in ('ref', 'ref_alt_southern', 'emo_4_delight', 'emo_2_wry_tired')]:
    add(p, 'src_lv_hester', 'neg_src', SRC)
for p in [f'{V7}/find_librivox/samples/{n}.wav' for n in ('lv_castille', 'lv_castille_fable')] + [f'{V7}/shortlist/refs/lv_castille/{n}.wav' for n in ('ref', 'ref_alt_accent', 'emo_3_fed_up')]:
    add(p, 'src_lv_castille', 'neg_src', SRC)
# 3. not heard by the user (report only)
add(f'{V7}/find_globe/samples/S_007685.wav', 'globe_S_007685', 'unheard', 'blend partner in B and C (30 %); GLOBE V2 twenties (predicted), CV self-report thirties')
for p in sorted(glob.glob(f'{V7}/find_librivox/samples/lv_*.wav')):
    n = os.path.basename(p)[:-4]
    base = n.replace('2', '').replace('_fable', '')
    if base in ('lv_hester', 'lv_castille'): continue
    add(p, base, 'unheard', 'LibriVox reader screened in round 7; no age label')
for p in sorted(glob.glob(f'{V7}/find_acting/samples/*.wav')):
    add(p, os.path.basename(p)[:-4], 'unheard', 'round-7 acting/podcast finder sample; no age label')
# 4. labelled population: VCTK (age stated in speaker-info)
for j in sorted(glob.glob(f'{M}/data/vctk/vctk_*.json')):
    d = json.load(open(j)); age = int(d['age'])
    grp = 'pos_vctk' if 20 <= age <= 24 else ('mid_vctk' if age >= 25 else 'excluded_minor')
    if grp == 'excluded_minor': continue
    for fn in d['outputs']:
        add(f'{M}/data/vctk/{fn}', 'vctk_' + d['speaker'], grp, f"VCTK speaker-info age {age}, {d['accent']} {d['region']}", age=age)
# 5. labelled population: GLOBE (V2 labels; weak evidence)
idx = json.load(open(f'{V7}/find_globe/work/index.json'))
AGEMAP = {'twenties': 25, 'thirties': 35, 'fourties': 45, 'fifties': 55, 'sixties': 65, 'seventies': 75, 'eighties': 85}
seen = set(r['id'] for r in rows)
dup_of = {s: g for g in json.load(open(f'{V7}/find_globe/work/dupes.json'))['groups'] for s in g}
def gadd(p, s):
    v = idx.get(s)
    if not v or v['gender'][0] != 'female' or v['age'][0] == 'teens': return
    if s in ('S_002191', 'S_008023', 'S_007685', 'S_020205'): return
    if any(('globe_' + d) in seen for d in dup_of.get(s, [s])): return
    band = v['age'][0]
    grp = 'pos_globe' if band == 'twenties' else ('mid_globe' if band == 'thirties' else 'old_globe')
    add(p, 'globe_' + s, grp, f"GLOBE_V2 label {band}, {v['acc'][0]}", age=AGEMAP[band]); seen.add('globe_' + s)
for p in sorted(glob.glob(f'{V7}/find_globe/work/screen/S_*.wav')):
    gadd(p, os.path.basename(p)[:-4])
for p in sorted(glob.glob(f'{M}/data/globe/globe_S_*.flac')):
    gadd(p, os.path.basename(p)[6:-5])
json.dump(rows, open(sys.argv[1], 'w'), indent=1)
import collections
print(collections.Counter(r['group'] for r in rows))
print(collections.Counter(r['group'] for r in {r['id']: r for r in rows}.values()))
