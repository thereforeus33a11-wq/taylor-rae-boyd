"""Stage B3 (CPU): word-level speaker labels from fine ECAPA windows (0.8 s / 0.1 s), anchored on the coarse
seed-based labels; energy-pause phrases labelled by speaker; only phrases made wholly of HER words; 2-15 s chunks; per-chunk checks; name/family/charity filter.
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
    d['A'] = bool(not (d['fmarg'] < -0.05 or (d['fmarg'] < 0.05 and d['cmarg'] < 0.0)))

EXCL = [(0.0, 205.5, 'intro by hosts'), (276.0, 292.5, 'her self-introduction'), (1394.0, 1700.0, 'charity, race and family story'), (2068.5, 1e9, 'outro by hosts')]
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


# ---- phrases: speech islands between energy pauses (frame dB < -45 for >= 0.15 s)
from scipy.ndimage import median_filter
sdb = median_filter(rdb, size=3)
PAUSE_DB = float(os.environ.get('PAUSE_DB', '-40'))
sil = sdb < PAUSE_DB
pauses, i, n = [], 0, len(sil)
while i < n:
    if sil[i]:
        j = i
        while j < n and sil[j]: j += 1
        if (j - i) * 0.01 >= float(os.environ.get('MIN_PAUSE', '0.12')): pauses.append((rt[i] - 0.005, rt[j - 1] + 0.005))
        i = j
    else:
        i += 1
phr = []
for (a0, a1), (b0, b1) in zip([(-1.0, 0.0)] + pauses, pauses + [(rt[-1], rt[-1] + 1)]):
    if b0 > a1: phr.append({'s': a1, 'e': b0, 'pause_before': a1 - a0, 'pause_after': b1 - b0})
for p in phr: p['words'] = []
starts = np.array([p['s'] for p in phr])
for d in words:
    mid = (d['s'] + d['e']) / 2
    k = int(np.searchsorted(starts, mid) - 1)
    if 0 <= k < len(phr) and mid <= phr[k]['e'] + 0.05:
        phr[k]['words'].append(d)
    else:  # word in a pause by whisper timing: attach to nearest phrase
        k2 = int(np.argmin([min(abs(mid - p['s']), abs(mid - p['e'])) for p in phr[max(0, k - 1):k + 2]])) + max(0, k - 1)
        phr[k2]['words'].append(d)
for p in phr:
    m = (fc >= p['s']) & (fc <= p['e'])
    if not m.any():
        m = np.zeros(len(fc), bool); m[np.argmin(np.abs(fc - (p['s'] + p['e']) / 2))] = True
    p['fmarg_mean'] = float(fmarg[m].mean()); p['fmarg_min'] = float(fmarg[m].min())
    bw = m & (FS.argmax(1) != 0) & (fact > -40) & (fother - fsimA > 0.08)
    strong = bool((m & (fact > -40) & (fother - fsimA > 0.2)).any())
    idxs = np.where(bw)[0]; consec = bool(len(idxs) >= 2 and (np.diff(idxs) == 1).any())
    p['fbad'] = int(strong or consec)
    p['fbad_list'] = [[round(float(fc[k]), 2), round(float(fother[k] - fsimA[k]), 2), round(float(fact[k]), 1)] for k in idxs]
    if p['words']:
        p['her'] = bool(all(d['A'] for d in p['words']) and p['fbad'] == 0)
    else:  # wordless sound (laugh, breath, noise): hers only if clearly her voice
        p['her'] = bool(p['fmarg_mean'] > 0.15 and p['fbad'] == 0 and (p['e'] - p['s']) < 1.5)
    p['wordless'] = not p['words']
    ptxt = ''.join(d['w'] for d in p['words'])
    p['blocked'] = bool(excluded(p['s'], p['e']) or NAMES.search(ptxt) or FAMILY.search(ptxt))
    if p['blocked']: p['her'] = False
print('blocked phrases (names/family/excluded ranges)', sum(p['blocked'] for p in phr))
print('phrases', len(phr), 'hers', sum(p['her'] for p in phr), 'her minutes', round(sum(p['e'] - p['s'] for p in phr if p['her']) / 60, 1))

# ---- group consecutive HER phrases into 2-15 s chunks (cuts in the middle of pauses)
groups, cur = [], []
for p in phr:
    if p['her'] and (not cur or p['s'] - cur[-1]['e'] <= 1.5):
        cur.append(p)
    else:
        if cur: groups.append(cur)

        cur = [p] if p['her'] else []
if cur: groups.append(cur)

# turn-boundary guard: a group edge that touches another speaker's phrase (not a pause >= 0.5 s, not a blocked
# phrase of hers) loses its edge phrase, because word timings are least reliable exactly there.
pidx = {id(p): k for k, p in enumerate(phr)}
def other_spk(p):
    return (not p['her']) and not (p['blocked'] and p['words'] and all(d['A'] for d in p['words']))
trimmed = []
lost = 0.0
for g in groups:
    g = list(g)
    while g:
        k = pidx[id(g[0])]
        if k > 0 and other_spk(phr[k - 1]) and g[0]['pause_before'] < 0.5:
            lost += g[0]['e'] - g[0]['s']; g.pop(0)
        else:
            break
    while g:
        k = pidx[id(g[-1])]
        if k + 1 < len(phr) and other_spk(phr[k + 1]) and g[-1]['pause_after'] < 0.5:
            lost += g[-1]['e'] - g[-1]['s']; g.pop()
        else:
            break
    if g: trimmed.append(g)
print('turn-boundary guard: groups', len(groups), '->', len(trimmed), 'speech removed', round(lost / 60, 2), 'min')
groups = trimmed

def pad_lo(p): return min(0.25, p['pause_before'] / 2)
def pad_hi(p): return min(0.3, p['pause_after'] / 2)
chunks_p = []
for g in groups:
    i = 0
    while i < len(g):
        best = None
        for j in range(i, len(g)):
            dur = (g[j]['e'] + pad_hi(g[j])) - (g[i]['s'] - pad_lo(g[i]))
            if dur > float(os.environ.get('MAX_DUR', '15.0')): break
            if dur >= float(os.environ.get('MIN_DUR', '2.0')):
                last = g[j]['words'][-1]['w'].strip() if g[j]['words'] else ''
                sc = (1.5 if last[-1:] in '.?!' else 0.0) + min(g[j]['pause_after'], 1.0) + dur / 6
                if best is None or sc >= best[0]: best = (sc, j)
        if best is None:
            if (g[i]['e'] - g[i]['s']) > 15.0: print('long phrase skipped', round(g[i]['s'], 1), round(g[i]['e'] - g[i]['s'], 1))
            i += 1; continue
        chunks_p.append(g[i:best[1] + 1]); i = best[1] + 1

widx = {id(d): k for k, d in enumerate(words)}
chunks = []
for cp in chunks_p:
    s0 = cp[0]['s'] - pad_lo(cp[0]); s1 = cp[-1]['e'] + pad_hi(cp[-1])
    cw = [d for p in cp for d in p['words']]
    if not cw: continue
    g0, g1 = widx[id(cw[0])], widx[id(cw[-1])]
    inner = (fs >= s0) & (fs + 0.8 <= s1)
    act = inner & (fact > -40)
    bad = act & (FS.argmax(1) != 0) & (fother - fsimA > 0.08)
    text = ''.join(d['w'] for d in cw).strip()
    rec = {'start': round(s0, 3), 'end': round(s1, 3), 'dur': round(s1 - s0, 3), 'text': text, 'n_words': len(cw),
           'n_phrases': len(cp), 'n_wordless_phrases': sum(p['wordless'] for p in cp),
           'pause_before_s': round(cp[0]['pause_before'], 2), 'pause_after_s': round(cp[-1]['pause_after'], 2),
           'word_prob_mean': round(float(np.mean([d['p'] for d in cw])), 3),
           'fine_active_windows': int(act.sum()), 'fine_bad_windows': int(bad.sum()),
           'fine_bad_at': [round(float(fs[k] + 0.4), 2) for k in np.where(bad)[0]][:10],
           'fine_marg_min_active': round(float(fmarg[act].min()), 3) if act.any() else None,
           'fine_simA_mean': round(float(fsimA[act].mean()), 3) if act.any() else None,
           'coarse_simA_mean': round(float(Sco[(ws >= s0) & (ws + 1.5 <= s1), 0].mean()), 3) if ((ws >= s0) & (ws + 1.5 <= s1)).any() else None,
           'word_fmarg_min': round(min(d['fmarg'] for d in cw), 3),
           'low_f0_run_s': round(low_f0_run(s0, s1), 2),
           'excluded_range': excluded(s0, s1), 'name_hit': NAMES.findall(text), 'family_hit': FAMILY.findall(text),
           'prev_ctx': ''.join(f"{d['w']}<{'A' if d['A'] else 'x'}>" for d in words[max(0, g0 - 8):g0]),
           'next_ctx': ''.join(f"{d['w']}<{'A' if d['A'] else 'x'}>" for d in words[g1 + 1:g1 + 9])}
    chunks.append(rec)
json.dump({'fine_cos': {'A-C': float(fA @ fC), 'A-K': float(fA @ fK)}, 'pause_db': PAUSE_DB, 'chunks': chunks}, open(f'{O}/candidates3.json', 'w'), indent=1)
np.savez(f'{O}/fine_centroids.npz', A=fA, C=fC, K=fK)
json.dump([{k: (float(p[k]) if k in ('s', 'e') else p[k]) for k in ('s', 'e', 'her', 'wordless', 'fmarg_mean', 'fbad', 'blocked')} | {'text': ''.join(d['w'] for d in p['words']), 'wl': [[round(d['s'],2), d['w'], bool(d['A']), round(d['fmarg'],2), round(d['cmarg'],2)] for d in p['words']], 'fbad_list': p.get('fbad_list', [])} for p in phr], open(f'{O}/phrases.json', 'w'))
tot = sum(c['dur'] for c in chunks)
ok = [c for c in chunks if not c['excluded_range'] and not c['name_hit'] and not c['family_hit'] and c['fine_bad_windows'] == 0 and 2.0 <= c['dur'] <= 15.0]
print('chunks', len(chunks), 'minutes', round(tot / 60, 2), '| passing all checks', len(ok), 'minutes', round(sum(c['dur'] for c in ok) / 60, 2))
for k in ('excluded_range', 'name_hit', 'family_hit'):
    print(' flagged by', k, sum(bool(c[k]) for c in chunks))
print(' flagged by fine_bad_windows', sum(c['fine_bad_windows'] > 0 for c in chunks))
