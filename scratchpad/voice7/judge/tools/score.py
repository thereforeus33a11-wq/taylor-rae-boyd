"""Aggregate the judge step: blind emotion (emotion_judge.py), accent (accent_judge.py), prosody (blandness.py) and the
timbre check into per-voice numbers, pass bars and a ranking. Writes judge/scores.json. Plain python3."""
import json, os, statistics as st
V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{V}/voice7/judge'
LABELS = ['happy', 'amused/laughing', 'teasing', 'annoyed', 'angry', 'sad', 'tender/caring', 'tired', 'excited', 'neutral']
# Accepted blind labels per line (full credit, half credit). Moods from voice6/plan/lines10.json; the judge never saw them.
ACCEPT = {
    0: ({'happy'}, {'excited', 'amused/laughing', 'tender/caring'}),            # warm hello (sunny)
    1: ({'teasing'}, {'amused/laughing'}),                                       # teasing flirt
    2: ({'teasing', 'tender/caring'}, {'neutral', 'annoyed'}),                   # blunt honesty delivered sweetly (firm)
    3: ({'annoyed'}, {'angry', 'amused/laughing'}),                              # irritated at bike, comic, then sunny
    4: ({'amused/laughing', 'excited', 'happy'}, {'teasing'}),                   # delighted by gossip, laughing
    5: ({'tired'}, {'neutral', 'tender/caring'}),                                # lazy porch at dusk
    6: ({'happy', 'teasing'}, {'neutral', 'amused/laughing'}),                   # confident wrong explanation (sunny)
    7: ({'amused/laughing'}, {'happy', 'excited'}),                              # funny story, laughing mid-line
    8: ({'annoyed'}, {'angry'}),                                                 # exasperated at a customer
    9: ({'tender/caring'}, set()),                                               # soft and caring
}


def norm(l):
    l = str(l).strip().lower()
    for L in LABELS:
        if l == L or l == L.split('/')[0]: return L
    return l


def emo_score(line, x):
    full, half = ACCEPT[line]
    e, e2 = norm(x.get('emotion')), norm(x.get('second_emotion'))
    if e in full: return 1.0
    if e in half or e2 in full: return 0.5
    return 0.0


def yes(v): return str(v).strip().lower().startswith('y')
def isfam(v): return str(v or 'none').strip().lower() not in ('none', '', 'no', 'n/a', 'null')
def mean(xs): xs = [x for x in xs if isinstance(x, (int, float))]; return round(sum(xs) / len(xs), 2) if xs else None


def answers(res, vid):
    return [x for k, x in res.items() if k.startswith(vid + '|') and not k.endswith('|summary') and 'error' not in x]


# ---------- emotion ----------
unb = json.load(open(f'{J}/work/emo_unblind_all.json'))
emo = {}
for f in ('emo_out_A.json', 'emo_out_B.json'):
    p = f'{J}/work/{f}'
    if os.path.exists(p): emo.update(json.load(open(p)))
voices = sorted({u['voice'] for u in unb.values()})
per = {v: {'lines': {}} for v in voices}
for vid, u in unb.items():
    xs = answers(emo, vid)
    if xs: per[u['voice']]['lines'][u['line']] = xs
# ---------- accent ----------
aun = json.load(open(f'{J}/work/acc_unblind_all.json'))
acc = json.load(open(f'{J}/work/acc_out_all.json'))
pros = json.load(open(f'{J}/prosody.json'))
tc = json.load(open(f'{J}/TIMBRE_CHECK.json')) if os.path.exists(f'{J}/TIMBRE_CHECK.json') else None
cal = json.load(open(f'{J}/calib/summary.json')) if os.path.exists(f'{J}/calib/summary.json') else {}
GIRL_REAL = cal.get('real_girlish_rate')
out = {}
for v in voices:
    L = per[v]['lines']
    if not L: continue
    xs = [x for xx in L.values() for x in xx]
    acc_line = {l: round(sum(emo_score(l, x) for x in L[l]) / len(L[l]), 3) if l in L else 0.0 for l in range(10)}
    o = {'n_lines_judged': len(L), 'n_answers': len(xs), 'emotion_acc': round(sum(acc_line.values()) / 10, 3), 'emotion_acc_by_line': acc_line,
         'heard_by_line': {l: [norm(x.get('emotion')) for x in L[l]] for l in sorted(L)}}
    for k in ('intensity', 'liveliness', 'real_person', 'naturalness'): o[k] = mean([x.get(k) for x in xs])
    ages = [float(x['age']) for x in xs if isinstance(x.get('age'), (int, float)) or str(x.get('age', '')).replace('.', '').isdigit()]
    o['age_median'] = st.median(ages) if ages else None
    for f in ('girlish', 'breathy', 'cartoon'): o[f'{f}_rate_emotion'] = round(sum(yes(x.get(f)) for x in xs) / len(xs), 3)
    o['famous'] = [x.get('famous_person') for x in xs if isfam(x.get('famous_person'))]
    ah = [str(x.get('accent_heard', '')).lower() for x in xs]
    o['southern_heard_rate'] = round(sum(('south' in a or 'texa' in a or 'country' in a or 'appalach' in a) for a in ah) / len(ah), 3)
    # same lines as the flat anchor B (lines 0, 3, 4)
    o['anchor_lines_034'] = {k: mean([x.get(k) for l in (0, 3, 4) for x in L.get(l, [])]) for k in ('liveliness', 'real_person', 'intensity', 'naturalness')}
    o['anchor_lines_034']['emotion_acc'] = round(sum(acc_line[l] for l in (0, 3, 4)) / 3, 3)
    # accent
    aid = [k for k, u in aun.items() if u == v]
    a = answers(acc, aid[0]) if aid else []
    a = [x for x in a if 'native_rural_texan' in x]
    o['accent'] = {'n': len(a), 'avg': mean([x['native_rural_texan'] for x in a]), 'scores': [x['native_rural_texan'] for x in a],
                   'heard': [x.get('accent_heard') for x in a], 'cartoon_rate': round(sum(yes(x.get('cartoon')) for x in a) / len(a), 3) if a else None,
                   'girlish_rate': round(sum(yes(x.get('girlish')) for x in a) / len(a), 3) if a else None,
                   'famous': [x.get('famous_person') for x in a if isfam(x.get('famous_person'))], 'ages': [x.get('age') for x in a]}
    allx = xs + a
    o['girlish_rate_all'] = round(sum(yes(x.get('girlish')) for x in allx) / len(allx), 3)
    o['cartoon_rate_all'] = round(sum(yes(x.get('cartoon')) for x in allx) / len(allx), 3)
    o['prosody'] = {k: pros[v].get(k) for k in ('liveliness', 'spread', 'contrast_st', 'flare_bright_minus_sleepy_st', 'flare_above_sleepy', 'bright_above_sleepy', 'meets_plan_target', 'f0_median_hz')}
    if tc and v in tc['voices']:
        t = tc['voices'][v]
        o['timbre'] = {'distinct_pass': t['distinct_pass'], 'distinct_pass_strict_z': t.get('distinct_pass_strict_z'), 'one_voice_pass': t['one_voice_pass'],
                       'nearest': {M: {'source': t['models'][M]['nearest_source'], 'cos_k10': t['models'][M]['nearest_source_mean_k10'], 'bar_k10': t['models'][M]['bar_k10'],
                                       'stranger_p99_k10': t['models'][M]['stranger_p99_k10'],
                                       'margin_to_p99': round(t['models'][M]['stranger_p99_k10'] - t['models'][M]['nearest_source_mean_k10'], 4)} for M in ('ecapa', 'wavlm')},
                       'one_voice_frac': {M: t['models'][M]['one_voice']['frac_above_clip_bar'] for M in ('ecapa', 'wavlm')},
                       'nn_z': {M: t['models'][M]['nn_z'] for M in ('ecapa', 'wavlm')}}
    # pass bars
    ACC_BAR = cal.get('accent_bar', 6.0)
    bars = {
        'emotion_acc>=0.6': o['emotion_acc'] >= 0.6,
        'liveliness>=7': (o['liveliness'] or 0) >= 7,
        'real_person>=7': (o['real_person'] or 0) >= 7,
        'naturalness>=7': (o['naturalness'] or 0) >= 7,
        'age_median_18-28': o['age_median'] is not None and 18 <= o['age_median'] <= 28,
        f'accent>={ACC_BAR}': (o['accent']['avg'] or 0) >= ACC_BAR,
        'distinct': bool(o.get('timbre', {}).get('distinct_pass')),
        'one_voice': bool(o.get('timbre', {}).get('one_voice_pass')),
        'no_famous': not o['famous'] and not o['accent']['famous'],
        'no_girlish_majority': o['girlish_rate_all'] <= 0.5,
        'no_cartoon_majority': o['cartoon_rate_all'] <= 0.5,
    }
    o['bars'] = bars
    o['n_bars_passed'] = sum(bars.values()); o['all_pass'] = all(bars.values())
    o['fails'] = [k for k, b in bars.items() if not b]
    o['composite'] = round(10 * o['emotion_acc'] + (o['liveliness'] or 0) + (o['real_person'] or 0) + (o['naturalness'] or 0) + (o['accent']['avg'] or 0), 2)
    out[v] = o
# flat anchor B (b22 H_l1) on lines 0, 3, 4, scored with the same accept table
ce = json.load(open(f'{J}/calib/emo_out.json'))
anc = {l: answers(ce, k) for l, k in ((0, 'c10'), (3, 'c11'), (4, 'c12'))}
ax = [x for xs in anc.values() for x in xs]
anchor = {k: mean([x.get(k) for x in ax]) for k in ('liveliness', 'real_person', 'intensity', 'naturalness')}
anchor['emotion_acc'] = round(sum(sum(emo_score(l, x) for x in xs) / len(xs) for l, xs in anc.items()) / 3, 3)
for v, o in out.items():
    o['vs_flat_anchor_lines034'] = {k: round(o['anchor_lines_034'][k] - anchor[k], 2) for k in anchor}
rank = sorted(out, key=lambda v: (-out[v]['all_pass'], -out[v]['n_bars_passed'], -out[v]['composite']))
json.dump({'flat_anchor_B_lines034': anchor, 'accept_table': {l: [sorted(a), sorted(b)] for l, (a, b) in ACCEPT.items()}, 'rank': rank, 'voices': out}, open(f'{J}/scores.json', 'w'), indent=1)
for v in rank:
    o = out[v]
    print(f"{v:14s} bars {o['n_bars_passed']:2d}/11 comp {o['composite']:5.1f} emo {o['emotion_acc']:.2f} live {o['liveliness']} real {o['real_person']} nat {o['naturalness']} "
          f"age {o['age_median']} acc {o['accent']['avg']} girl {o['girlish_rate_all']} cart {o['cartoon_rate_all']} fam {o['famous'] + o['accent']['famous']} "
          f"south {o['southern_heard_rate']} | fails {o['fails']}")
