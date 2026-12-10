"""Stage B2 (CPU): word-level speaker labels from fine ECAPA windows (0.8 s / 0.1 s), anchored on the coarse
seed-based labels; conservative runs of HER words only; 2-15 s chunks; per-chunk checks; name/family/charity filter.
Usage: python -I diar_b2.py <stageA dir> <stageB dir (coarse)> <out dir>"""
import json, re, sys, os
import numpy as np

A, B, O = sys.argv[1:4]
os.makedirs(O, exist_ok=True)
asr = json.load(open(f'{A}/asr.json'))
cz = np.load(f'{B}/centroids.npz'); cA, cC, cK = cz['A'], cz['C'], cz['K']
ew = np.load(f'{A}/ecapa_win.npz'); ws = ew['start']; E = ew['emb'].astype(np.float64); E /= np.linalg.norm(E, axis=1, keepdims=True)
Sco = np.stack([E @ cA, E @ cC, E @ cK], 1); colab = Sco.argmax(1); srt = np.sort(Sco, 1); comarg = srt[:, -1] - srt[:, -2]
fw = np.load(f'{A}/ecapa_fine.npz'); fs = fw['start']; F = fw['emb'].astype(np.float64); F /= np.linalg.norm(F, axis=1, keepdims=True)
fc = fs + 0.4
f0z = np.load(f'{A}/f0.npz'); ft, f0, ht, hnr = f0z['t'], f0z['f0'], f0z['hnr_t'], f0z['hnr']
rz = np.load(f'{A}/rms.npz'); rt, rdb = rz['t'], rz['db']

# fine training labels: fine window inside coarse windows that all agree with margin > 0.25
flab = np.full(len(fs), -1)
for i, s in enumerate(fs):
    m = (ws <= s) & (ws + 1.5 >= s + 0.8)
    if m.sum() >= 2 and len(set(colab[m])) == 1 and comarg[m].min() > 0.25:
        flab[i] = colab[m][0]
fcent = []
for k in range(3):
    c = F[flab == k].mean(0); fcent.append(c / np.linalg.norm(c))
fA, fC, fK = fcent
print('fine training windows', [(flab == k).sum() for k in range(3)], 'fine cos A-C %.3f A-K %.3f' % (fA @ fC, fA @ fK))
FS = np.stack([F @ fA, F @ fC, F @ fK], 1)
fsimA = FS[:, 0]; fother = FS[:, 1:].max(1); fmarg = fsimA - fother
# window-level agreement on the training windows (sanity)
tr = flab >= 0
print('fine argmax agreement with coarse on training windows: %.3f' % (FS[tr].argmax(1) == flab[tr]).mean())

# window activity (mean frame dB)
def mean_db(s0, s1):
    m = (rt >= s0) & (rt < s1)
    return float(np.mean(rdb[m])) if m.any() else -120.0
fact = np.array([mean_db(s, s + 0.8) for s in fs])

words = []
for s in asr['segments']:
    for w in s['words']:
        if w[1] > w[0]:
            words.append({'s': float(w[0]), 'e': float(w[1]), 'w': w[2], 'p': float(w[3])})
words.sort(key=lambda d: d['s'])
for d in words:
    m = (fc >= d['s']) & (fc <= d['e'])
    if not m.any():
        m = np.zeros(len(fc), bool); m[np.argmin(np.abs(fc - (d['s'] + d['e']) / 2))] = True
    cm = (ws + 0.75 >= d['s'] - 0.25) & (ws + 0.75 <= d['e'] + 0.25)
    d['fmarg'] = float(fmarg[m].mean()); d['fmarg_min'] = float(fmarg[m].min())
    d['cmarg'] = float((Sco[cm, 0] - Sco[cm, 1:].max(1)).mean()) if cm.any() else 0.0
    d['A'] = d['fmarg'] > 0.05 and d['cmarg'] > 0.0

EXCL = [(0.0, 205.5, 'intro by hosts'), (1394.0, 1700.0, 'charity, race and family story'), (2068.5, 1e9, 'outro by hosts')]
def excluded(s0, s1):
    return [r for a, b, r in EXCL if s1 > a and s0 < b]

NAMES = re.compile(r"ashley|fontenot|fatno|twisted|cooper|life ?fund|houma|homa|helma|home is small|terrebonne|tarabone|tgmc|"
                   r"lafayette|tulane|nicu|amber|janae|john|remy|ridge|mike|stephanie|kyle|caroline|superhuman|joe b|\.org|\.com|sc ?2016", re.I)
FAMILY = re.compile(r"my son|my boys|my husband|husband|mother of|mothers of|my kids|older child|was born|baby|babies", re.I)

def low_f0_run(s0, s1):
    m = (ft >= s0) & (ft < s1); t, f = ft[m], f0[m]
    h = np.interp(t, ht, hnr); bad = (f > 70) & (f < 140) & (h > 6)
    best = run = 0
    for b in bad:
        run = run + 1 if b else 0; best = max(best, run)
    return best * 0.01

def lowest_energy(t0, t1):
    m = (rt >= t0) & (rt <= t1)
    return float(rt[m][np.argmin(rdb[m])]) if m.any() else (t0 + t1) / 2

# runs of HER words (any non-A word breaks the run; long pauses too)
runs, cur = [], []
for d in words:
    if d['A'] and (not cur or d['s'] - cur[-1]['e'] <= 1.5):
        cur.append(d)
    else:
        if cur: runs.append(cur)
        cur = [d] if d['A'] else []
if cur: runs.append(cur)
print('runs', len(runs), 'minutes', round(sum(r[-1]['e'] - r[0]['s'] for r in runs) / 60, 1))

def split_run(r):
    out, i = [], 0
    while i < len(r):
        st = r[i]['s']; best = None; fb = None
        for j in range(i, len(r)):
            dur = r[j]['e'] - st
            if dur > 14.4: break
            gap = (r[j + 1]['s'] - r[j]['e']) if j + 1 < len(r) else 9.0
            if dur >= 2.0 and gap >= 0.15:
                sc = (2.0 if r[j]['w'].strip()[-1:] in '.?!,' else 0.0) + min(gap, 1.0) * 1.5 + dur / 7
                if best is None or sc >= best[0]: best = (sc, j)
            if dur >= 2.0 and gap >= 0.06:
                if fb is None or gap >= fb[0]: fb = (gap, j)
        pick = best or fb
        if pick is None:
            i += 1; continue
        out.append(r[i:pick[1] + 1]); i = pick[1] + 1
    return out

widx = {id(d): k for k, d in enumerate(words)}
chunks = []
for r in runs:
    for cw in split_run(r):
        g0, g1 = widx[id(cw[0])], widx[id(cw[-1])]
        prev = words[g0 - 1] if g0 > 0 else None; nxt = words[g1 + 1] if g1 + 1 < len(words) else None
        lo = cw[0]['s'] - 0.3 if prev is None else max(prev['e'] + (0.0 if prev['A'] else 0.3), cw[0]['s'] - 0.3)
        hi = cw[-1]['e'] + 0.35 if nxt is None else min(nxt['s'] - (0.0 if nxt['A'] else 0.3), cw[-1]['e'] + 0.35)
        if lo > cw[0]['s'] - 0.03 or hi < cw[-1]['e'] + 0.03:
            reason_pad = 'no room for a clean edge'
        else:
            reason_pad = None
        s0 = lowest_energy(lo, cw[0]['s'] - 0.02) if lo < cw[0]['s'] - 0.02 else cw[0]['s'] - 0.02
        s1 = lowest_energy(cw[-1]['e'] + 0.02, hi) if hi > cw[-1]['e'] + 0.02 else cw[-1]['e'] + 0.02
        s0 = max(s0 - 0.04, lo); s1 = min(s1 + 0.04, hi)
        inner = (fs >= s0) & (fs + 0.8 <= s1)
        act = inner & (fact > np.percentile(fact[inner], 90) - 25) if inner.any() else inner
        bad = act & (FS.argmax(1) != 0) & (fother - fsimA > 0.05)
        text = ''.join(d['w'] for d in cw).strip()
        rec = {'start': round(s0, 3), 'end': round(s1, 3), 'dur': round(s1 - s0, 3), 'text': text, 'n_words': len(cw),
               'word_prob_mean': round(float(np.mean([d['p'] for d in cw])), 3),
               'fine_active_windows': int(act.sum()), 'fine_bad_windows': int(bad.sum()),
               'fine_bad_at': [round(float(fs[k] + 0.4), 2) for k in np.where(bad)[0]][:10],
               'fine_marg_min_active': round(float(fmarg[act].min()), 3) if act.any() else None,
               'fine_simA_mean': round(float(fsimA[act].mean()), 3) if act.any() else None,
               'word_fmarg_min': round(min(d['fmarg'] for d in cw), 3),
               'low_f0_run_s': round(low_f0_run(s0, s1), 2),
               'excluded_range': excluded(s0, s1), 'name_hit': NAMES.findall(text), 'family_hit': FAMILY.findall(text),
               'edge_problem': reason_pad,
               'prev_ctx': ''.join(f"{d['w']}<{'A' if d['A'] else 'x'}>" for d in words[max(0, g0 - 8):g0]),
               'next_ctx': ''.join(f"{d['w']}<{'A' if d['A'] else 'x'}>" for d in words[g1 + 1:g1 + 9])}
        chunks.append(rec)
json.dump({'fine_cos': {'A-C': float(fA @ fC), 'A-K': float(fA @ fK)}, 'chunks': chunks}, open(f'{O}/candidates2.json', 'w'), indent=1)
np.savez(f'{O}/fine_centroids.npz', A=fA, C=fC, K=fK)
tot = sum(c['dur'] for c in chunks)
ok = [c for c in chunks if not c['excluded_range'] and not c['name_hit'] and not c['family_hit'] and c['fine_bad_windows'] == 0 and not c['edge_problem'] and 2.0 <= c['dur'] <= 15.0]
print('chunks', len(chunks), 'minutes', round(tot / 60, 2), '| passing all checks', len(ok), 'minutes', round(sum(c['dur'] for c in ok) / 60, 2))
for k in ('excluded_range', 'name_hit', 'family_hit', 'edge_problem'):
    print(' dropped by', k, sum(bool(c[k]) for c in chunks))
print(' dropped by fine_bad_windows', sum(c['fine_bad_windows'] > 0 for c in chunks))
