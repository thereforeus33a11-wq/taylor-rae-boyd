"""Source speaker-verification baseline: per source centroid, half-split same-speaker cosine, cross-source cosines,
clip-pair bars (ACCENT.md 3.5: bar = max(EER threshold, 1st pct of same-speaker pairs); 99th pct of different-speaker)."""
import glob, json, os, itertools, numpy as np
from b7 import IN, RES, SV_DIRS
from svemb import embed, centroid, cos
emb = {}
for sid, d in SV_DIRS.items():
    for p in sorted(glob.glob(f'{IN}/svclips/{d}/*.flac')):
        emb[p] = embed(p)
    print(sid, 'embedded', flush=True)
np.save(f'{RES}/emb_sources.npy', {p: {k: v.tolist() for k, v in e.items()} for p, e in emb.items()}, allow_pickle=True)
out = {'models': ['ecapa (speechbrain/spkrec-ecapa-voxceleb)', 'wavlm (microsoft/wavlm-base-plus-sv)'], 'sources': {}}
for M in ('ecapa', 'wavlm'):
    cents, halves = {}, {}
    for sid, d in SV_DIRS.items():
        ps = [p for p in emb if f'/svclips/{d}/' in p]
        A = [emb[p][M] for p in ps if os.path.basename(p).startswith('A_')]
        Bh = [emb[p][M] for p in ps if os.path.basename(p).startswith('B_')]
        cents[sid] = centroid(A + Bh); halves[sid] = (centroid(A), centroid(Bh))
        o = out['sources'].setdefault(sid, {'n_clips': len(ps), 'n_A': len(A), 'n_B': len(Bh)})
        o[f'{M}_half_split_cos'] = round(cos(*halves[sid]), 4)
        # clip level: each B clip against its own A centroid (same speaker), against other sources' centroids (different)
        o[f'{M}_clip_to_own_otherhalf_mean'] = round(float(np.mean([cos(e, halves[sid][0]) for e in Bh])), 4)
    out[f'{M}_cross_source_centroid_cos'] = {f'{a}|{b}': round(cos(cents[a], cents[b]), 4) for a, b in itertools.combinations(cents, 2)}
    same, diff = [], []
    for sid, d in SV_DIRS.items():
        es = [emb[p][M] for p in emb if f'/svclips/{d}/' in p]
        same += [cos(a, b) for a, b in itertools.combinations(es, 2)]
    sids = list(SV_DIRS)
    for a, b in itertools.combinations(sids, 2):
        ea = [emb[p][M] for p in emb if f'/svclips/{SV_DIRS[a]}/' in p]; eb = [emb[p][M] for p in emb if f'/svclips/{SV_DIRS[b]}/' in p]
        diff += [cos(x, y) for x in ea for y in eb]
    same, diff = np.array(same), np.array(diff)
    ths = np.linspace(-0.2, 1.0, 1201)
    frr = np.array([(same < t).mean() for t in ths]); far = np.array([(diff >= t).mean() for t in ths])
    k = int(np.argmin(np.abs(frr - far)))
    out[f'{M}_pairs'] = {'n_same': int(len(same)), 'n_diff': int(len(diff)), 'eer': round(float((frr[k] + far[k]) / 2), 4),
                         'eer_threshold': round(float(ths[k]), 4), 'same_p1': round(float(np.percentile(same, 1)), 4),
                         'same_median': round(float(np.median(same)), 4), 'diff_p99': round(float(np.percentile(diff, 99)), 4),
                         'diff_median': round(float(np.median(diff)), 4),
                         'bar': round(float(max(ths[k], np.percentile(same, 1))), 4)}
    np.save(f'{RES}/cents_{M}.npy', {s: c.tolist() for s, c in cents.items()}, allow_pickle=True)
json.dump(out, open(f'{RES}/sv_sources.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
print('SV-SOURCES-DONE', flush=True)
