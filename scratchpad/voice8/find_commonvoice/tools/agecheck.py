"""Self-reported Common Voice labels for GLOBE_V2 speaker ids, via GLOBE_V3 (same corpus, pinned revision, which keeps
the ORIGINAL Common Voice columns common_voice_age / _gender / _accents next to the model's predicted_* columns).
GLOBE_V2's own age/gender labels are partly model predictions (GLOBE 'populated all missing speaker metadata'), so they
are not evidence of age on their own.

python -I -B agecheck.py <ids.json: list of GLOBE_V2 speaker ids> <out.json> [threads]
1. For each id, read only the text columns (speaker_id, transcript) of its GLOBE_V2 row groups -> all her sentences.
2. Scan the text columns of all 187 GLOBE_V3 shards in RAM and match sentences (normalised).
3. Keep the largest run of matched rows (V3 rows are grouped by speaker; gaps <= 8 rows), and tally the Common Voice
   self-reported labels on that run.
Writes a compact JSON (no audio)."""
import sys, os, re, json, time, collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvlib, pyarrow.parquet as pq

V3 = 'https://huggingface.co/datasets/MushanW/GLOBE_V3/resolve/0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72/'
V2 = cvlib.BASE.replace('/main/', '/' + cvlib.GLOBE_SHA + '/')
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-\s]+', ' ', (s or '').lower())).strip()
ids = json.load(open(sys.argv[1])); OUT = sys.argv[2]; TH = int(sys.argv[3]) if len(sys.argv) > 3 else 12
idx = json.load(open(cvlib.IDX))


def v2_sentences(s):
    keys = sorted({(p, r // 100) for p, r, _ in idx[s]['rows']})
    out = []
    for p, rg in keys:
        for a in range(4):
            try:
                pf = pq.ParquetFile(cvlib.HttpFile(V2 + p))
                t = pf.read_row_group(rg, columns=['speaker_id', 'transcript']).to_pydict(); break
            except Exception:
                if a == 3: raise
                time.sleep(4)
        out += [norm(tr) for sp, tr in zip(t['speaker_id'], t['transcript']) if sp == s]
    return s, out


t0 = time.time()
with ThreadPoolExecutor(TH) as ex:
    SENT = dict(ex.map(v2_sentences, ids))
print('v2 sentences', {s: len(v) for s, v in SENT.items()}, round(time.time() - t0), 's', flush=True)
inv = collections.defaultdict(set)
for s, v in SENT.items():
    for x in v: inv[x].add(s)

COLS = ['common_voice_sentence', 'common_voice_path', 'common_voice_age', 'common_voice_gender', 'common_voice_accents',
        'predicted_age', 'predicted_gender', 'snr', 'utmos']


def scan(shard):
    for a in range(4):
        try:
            pf = pq.ParquetFile(cvlib.HttpFile(V3 + shard), pre_buffer=True)
            t = pf.read(columns=COLS).to_pydict(); break
        except Exception:
            if a == 3: return shard, 0, [], repr(a)
            time.sleep(5)
    hits = []
    for i, sen in enumerate(t['common_voice_sentence']):
        for s in inv.get(norm(sen), ()):
            hits.append((s, shard, i, *(t[c][i] for c in COLS[1:])))
    return shard, len(t['common_voice_sentence']), hits, None


shards = [f'data/train-{i:05d}-of-00181.parquet' for i in range(181)] + \
         [f'data/dev-{i:05d}-of-00003.parquet' for i in range(3)] + [f'data/test-{i:05d}-of-00003.parquet' for i in range(3)]
H = collections.defaultdict(list); nrows = 0; errs = []
with ThreadPoolExecutor(TH) as ex:
    for k, (shard, n, hits, err) in enumerate(ex.map(scan, shards)):
        nrows += n
        if err: errs.append(shard)
        for h in hits: H[h[0]].append(h[1:])
        if k % 30 == 0: print('shards', k + 1, 'rows', nrows, round(time.time() - t0), 's', flush=True)

res = {}
for s in ids:
    hs = sorted(H.get(s, []), key=lambda h: (h[0], h[1]))
    runs, cur = [], []
    for h in hs:
        if cur and (h[0] != cur[-1][0] or h[1] - cur[-1][1] > 8):
            runs.append(cur); cur = []
        cur.append(h)
    if cur: runs.append(cur)
    runs.sort(key=len, reverse=True)
    main = [r for r in runs if len(r) >= 5]  # a speaker can span a shard boundary: keep every sizeable run
    rows = [h for r in main for h in r]
    tally = lambda j: dict(collections.Counter(str(h[j]) for h in rows))
    res[s] = {'v2_sentences': len(SENT[s]), 'v3_matched_rows': len(rows), 'v3_runs': [[r[0][0], r[0][1], r[-1][1], len(r)] for r in main],
              'stray_hits_outside_runs': len(hs) - len(rows),
              'cv_age': tally(3), 'cv_gender': tally(4), 'cv_accents': tally(5), 'pred_age': tally(6), 'pred_gender': tally(7),
              'cv_paths_first5': [h[2] for h in rows[:5]],
              'snr_median': sorted(h[8] for h in rows)[len(rows) // 2] if rows else None,
              'utmos_median': sorted(h[9] for h in rows)[len(rows) // 2] if rows else None}
json.dump({'globe_v3_revision': '0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72', 'globe_v2_revision': cvlib.GLOBE_SHA,
           'v3_rows_scanned': nrows, 'v3_shards': len(shards), 'v3_shard_errors': errs, 'retrieved': time.strftime('%Y-%m-%d'),
           'speakers': res}, open(OUT, 'w'), indent=0)
for s, r in res.items(): print(s, r['v3_matched_rows'], r['cv_age'], r['cv_gender'], r['pred_age'])
print('done', round(time.time() - t0), 's; shard errors', errs)
