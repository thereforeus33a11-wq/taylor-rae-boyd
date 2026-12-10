"""Stage B (CPU): find HER speech from stage-A outputs. Seed-anchored speaker assignment (her verified guest-only ranges,
hosts from the intro), checked against unsupervised clustering; word labels; 2-15 s chunks; per-chunk checks.
Usage: python -I diar_b.py <stageA dir> <out dir>"""
import json, re, sys, os
import numpy as np

A, O = sys.argv[1], sys.argv[2]
os.makedirs(O, exist_ok=True)
asr = json.load(open(f'{A}/asr.json'))
ew = np.load(f'{A}/ecapa_win.npz'); ws, E = ew['start'], ew['emb'].astype(np.float64)
E /= np.linalg.norm(E, axis=1, keepdims=True)
wc = ws + 0.75
f0z = np.load(f'{A}/f0.npz'); ft, f0, ht, hnr = f0z['t'], f0z['f0'], f0z['hnr_t'], f0z['hnr']
rz = np.load(f'{A}/rms.npz'); rt, rdb = rz['t'], rz['db']

words = []
for s in asr['segments']:
    for w in s['words']:
        if w[1] > w[0]:
            words.append({'s': float(w[0]), 'e': float(w[1]), 'w': w[2], 'p': float(w[3]), 'seg': s['id']})
words.sort(key=lambda d: d['s'])
print('words', len(words), 'duration', asr['duration'])

# speech coverage per window
cov = np.zeros(len(ws))
wsArr = np.array([[d['s'], d['e']] for d in words])
for i, s0 in enumerate(ws):
    s1 = s0 + 1.5
    m = (wsArr[:, 1] > s0) & (wsArr[:, 0] < s1)
    if m.any():
        iv = np.clip(wsArr[m], s0, s1); cov[i] = (iv[:, 1] - iv[:, 0]).sum() / 1.5
speech = cov >= 0.5

def f0_med(s0, s1):
    m = (ft >= s0) & (ft < s1) & (f0 > 0)
    return float(np.median(f0[m])) if m.sum() > 10 else float('nan')

# --- seeds
SEED_A = [(369.0, 376.85), (1469.3, 1477.05), (1533.6, 1542.35)]
def in_ranges(s0, s1, R):
    return any(s0 >= a and s1 <= b for a, b in R)
seedA = np.array([in_ranges(s, s + 1.5, SEED_A) for s in ws]) & speech
cA = E[seedA].mean(0); cA /= np.linalg.norm(cA)
# hosts: speech windows in the intro (first 200 s); split male/female by window F0
intro = speech & (ws + 1.5 <= 200)
wf0 = np.array([f0_med(s, s + 1.5) for s in ws])
male = intro & (wf0 < 150); fem = intro & (wf0 >= 170)
cK = E[male].mean(0); cK /= np.linalg.norm(cK)
cC = E[fem].mean(0); cC /= np.linalg.norm(cC)
print('seed windows A', seedA.sum(), 'K', male.sum(), 'C', fem.sum())
print('seed cos A-K %.3f A-C %.3f C-K %.3f' % (cA @ cK, cA @ cC, cC @ cK))
for it in range(4):
    S = np.stack([E @ cA, E @ cC, E @ cK], 1)
    lab = S.argmax(1); srt = np.sort(S, 1); marg = srt[:, -1] - srt[:, -2]
    newc = []
    for k in range(3):
        m = speech & (lab == k) & (marg > 0.15)
        c = E[m].mean(0); newc.append(c / np.linalg.norm(c))
    cA, cC, cK = newc
    print(f'iter {it}: speech windows A {((lab==0)&speech).sum()} C {((lab==1)&speech).sum()} K {((lab==2)&speech).sum()}; '
          f'cos A-C {cA@cC:.3f} A-K {cA@cK:.3f} C-K {cC@cK:.3f}')
S = np.stack([E @ cA, E @ cC, E @ cK], 1)
simA = S[:, 0]; other = S[:, 1:].max(1); marginA = simA - other
for k, n in enumerate(['A', 'C', 'K']):
    m = speech & (S.argmax(1) == k)
    print(n, 'speech windows', m.sum(), 'minutes~', round(m.sum() * 0.25 / 60, 1), 'F0 median', np.nanmedian(wf0[m]).round(1))

# unsupervised cross-check
from sklearn.cluster import AgglomerativeClustering
idx = np.where(speech)[0]
cross = {}
for k in (3, 4):
    cl = AgglomerativeClustering(n_clusters=k, metric='cosine', linkage='average').fit_predict(E[idx])
    tab = {}
    for c in range(k):
        mm = cl == c
        tab[c] = {'n': int(mm.sum()), 'f0': round(float(np.nanmedian(wf0[idx][mm])), 1),
                  'seed_lab': np.bincount(S[idx][mm].argmax(1), minlength=3).tolist()}
    cross[k] = tab; print('agglo k', k, tab)

# --- word labels
for d in words:
    m = (wc >= d['s'] - 0.25) & (wc <= d['e'] + 0.25) & speech
    if not m.any():
        m = (np.abs(wc - (d['s'] + d['e']) / 2) <= 0.5)
    d['simA'] = float(simA[m].mean()); d['marg'] = float(marginA[m].mean())
    d['lab'] = 'A' if d['marg'] > 0.08 else ('O' if d['marg'] < -0.03 else 'U')

# noise floor: frames outside any word (+-0.1 s)
inword = np.zeros(len(rt), bool)
for d in words:
    inword[(rt >= d['s'] - 0.1) & (rt <= d['e'] + 0.1)] = True
floor = float(np.percentile(rdb[~inword & (rdb > -120)], 10))
print('noise floor (p10 of non-word frames) dB', round(floor, 1))

NAMES = re.compile(r"ashley|fontenot|twisted|cooper|life ?fund|houma|kyle|caroline|superhuman", re.I)
LAUGH = re.compile(r"\(|\)|\[|\]|laugh|haha|ha ha|hehe", re.I)

def low_f0_run(s0, s1):
    m = (ft >= s0) & (ft < s1)
    t, f = ft[m], f0[m]
    h = np.interp(t, ht, hnr)
    bad = (f > 70) & (f < 140) & (h > 6)
    best = run = 0
    for b in bad:
        run = run + 1 if b else 0; best = max(best, run)
    return best * 0.01

def gap_stats(s0, s1, cw):
    m = (rt >= s0) & (rt < s1)
    iw = np.zeros(m.sum(), bool); tt = rt[m]
    for d in cw:
        iw[(tt >= d['s'] - 0.08) & (tt <= d['e'] + 0.08)] = True
    g = rdb[m][~iw]; sp = rdb[m][iw]
    sp90 = float(np.percentile(sp, 90)) if len(sp) else float('nan')
    if len(g) < 15:
        return None, sp90
    return float(np.percentile(g, 50)), sp90

def lowest_energy(t0, t1):
    m = (rt >= t0) & (rt <= t1)
    if m.sum() < 1:
        return (t0 + t1) / 2
    return float(rt[m][np.argmin(rdb[m])])

# --- runs of her words
runs, cur = [], []
for i, d in enumerate(words):
    ok = d['lab'] == 'A' or (d['lab'] == 'U' and d['marg'] > 0.02 and cur)
    if ok and (not cur or d['s'] - cur[-1]['e'] <= 2.0):
        cur.append(d)
    else:
        if cur: runs.append(cur)
        cur = [d] if d['lab'] == 'A' else []
if cur: runs.append(cur)
# trim trailing U words
runs = [[w for w in r] for r in runs]
for r in runs:
    while r and r[-1]['lab'] != 'A': r.pop()
runs = [r for r in runs if r]
print('her runs', len(runs), 'minutes in runs', round(sum(r[-1]['e'] - r[0]['s'] for r in runs) / 60, 1))

wid = {id(d): i for i, d in enumerate(words)}
chunks = []
for r in runs:
    i = 0
    while i < len(r):
        st = r[i]['s']; best = None
        for j in range(i, len(r)):
            dur = r[j]['e'] - st
            if dur > 14.6: break
            gap = (r[j + 1]['s'] - r[j]['e']) if j + 1 < len(r) else 9.0
            if dur >= 2.2 and gap >= 0.12:
                sc = (2.0 if r[j]['w'].strip()[-1:] in '.?!' else 0.0) + min(gap, 1.0) + dur / 10
                if best is None or sc >= best[0]: best = (sc, j)
        if best is None:
            # skip ahead to next word after a pause
            i += 1; continue
        j = best[1]
        chunks.append(r[i:j + 1]); i = j + 1

out = []
for cw in chunks:
    gi0, gi1 = wid[id(cw[0])], wid[id(cw[-1])]
    prev = words[gi0 - 1] if gi0 > 0 else None
    nxt = words[gi1 + 1] if gi1 + 1 < len(words) else None
    s0 = cw[0]['s'] - 0.25 if prev is None else lowest_energy(max(prev['e'], cw[0]['s'] - 0.35), cw[0]['s'] - 0.02)
    s1 = cw[-1]['e'] + 0.3 if nxt is None else lowest_energy(cw[-1]['e'] + 0.02, min(nxt['s'], cw[-1]['e'] + 0.4))
    s0 = max(s0, cw[0]['s'] - 0.35); s1 = min(s1, cw[-1]['e'] + 0.4)
    inner = (ws >= s0 - 0.05) & (ws + 1.5 <= s1 + 0.05)
    gmed, sp90 = gap_stats(s0, s1, cw)
    text = ''.join(d['w'] for d in cw).strip()
    ctx_prev = [d for d in words[max(0, gi0 - 8):gi0]]
    ctx_next = [d for d in words[gi1 + 1:gi1 + 9]]
    near_other = [d for d in ctx_prev + ctx_next if d['lab'] != 'A' and (s0 - 0.6 <= d['e'] and d['s'] <= s1 + 0.6)]
    rec = {'start': round(s0, 3), 'end': round(s1, 3), 'dur': round(s1 - s0, 3), 'text': text,
           'n_words': len(cw), 'word_prob_mean': round(float(np.mean([d['p'] for d in cw])), 3),
           'word_prob_min': round(float(np.min([d['p'] for d in cw])), 3),
           'win_n': int(inner.sum()),
           'simA_mean': round(float(simA[inner].mean()), 3) if inner.any() else None,
           'simA_min': round(float(simA[inner].min()), 3) if inner.any() else None,
           'marg_mean': round(float(marginA[inner].mean()), 3) if inner.any() else None,
           'marg_min': round(float(marginA[inner].min()), 3) if inner.any() else None,
           'word_marg_min': round(min(d['marg'] for d in cw), 3),
           'n_U_words': sum(d['lab'] != 'A' for d in cw),
           'gap_med_db_rel_floor': None if gmed is None else round(gmed - floor, 1),
           'gap_med_db_rel_speech': None if gmed is None else round(gmed - sp90, 1),
           'low_f0_run_s': round(low_f0_run(s0, s1), 2),
           'f0_med': round(f0_med(s0, s1), 1),
           'name_hit': bool(NAMES.search(text)), 'laugh_tok': bool(LAUGH.search(text)),
           'other_within_0.6s': [[round(d['s'], 2), d['w'], d['lab']] for d in near_other],
           'ctx_prev': ''.join(f"{d['w']}<{d['lab']}>" for d in ctx_prev),
           'ctx_next': ''.join(f"{d['w']}<{d['lab']}>" for d in ctx_next)}
    out.append(rec)
json.dump({'floor_db': floor, 'centroid_cos': {'A-C': float(cA @ cC), 'A-K': float(cA @ cK), 'C-K': float(cC @ cK)},
           'cross_check': {str(k): v for k, v in cross.items()}, 'chunks': out}, open(f'{O}/candidates.json', 'w'), indent=1)
np.savez(f'{O}/centroids.npz', A=cA, C=cC, K=cK)
json.dump([{k: d[k] for k in ('s', 'e', 'w', 'p', 'lab', 'marg')} for d in words], open(f'{O}/words_labeled.json', 'w'))
print('chunks', len(out), 'minutes', round(sum(c['dur'] for c in out) / 60, 2))
