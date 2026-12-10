"""Second, independent age-evidence check: tie each GLOBE_V2 speaker id to its Common Voice contributor in the
Common Voice 17.0 English validated.tsv (HF mirror fsicoli/common_voice_17_0, pinned) by sentence overlap, then tally that
contributor's OWN self-reported labels over ALL of her validated CV17 clips (CV17 is newer than GLOBE's CV14 source, so
this also covers clips she recorded later). Streams the TSV through RAM. Output keeps only a 12-char client_id prefix.
python -I -B cvmatch.py <ids.json> <out.json>"""
import sys, os, re, json, time, collections, requests
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvlib, pyarrow.parquet as pq
URL = ('https://huggingface.co/datasets/fsicoli/common_voice_17_0/resolve/8262c16bf297c87a9cd88c51997c4758ed7a8ba2/'
       'transcript/en/validated.tsv')
V2 = cvlib.BASE.replace('/main/', '/' + cvlib.GLOBE_SHA + '/')
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-\s]+', ' ', (s or '').lower())).strip()
ids = json.load(open(sys.argv[1])); OUT = sys.argv[2]
idx = json.load(open(cvlib.IDX))


def v2_sentences(s):
    out = []
    for p, rg in sorted({(p, r // 100) for p, r, _ in idx[s]['rows']}):
        t = pq.ParquetFile(cvlib.HttpFile(V2 + p)).read_row_group(rg, columns=['speaker_id', 'transcript']).to_pydict()
        out += [norm(tr) for sp, tr in zip(t['speaker_id'], t['transcript']) if sp == s]
    return s, set(out)


with ThreadPoolExecutor(8) as ex: SENT = dict(ex.map(v2_sentences, ids))
inv = collections.defaultdict(set)
for s, v in SENT.items():
    for x in v: inv[x].add(s)
C = {}; M = collections.defaultdict(collections.Counter); hdr = None; n = 0
with requests.get(URL, stream=True, timeout=600) as r:
    r.raise_for_status(); buf = b''
    for chunk in r.iter_content(1 << 20):
        buf += chunk; lines = buf.split(b'\n'); buf = lines.pop()
        for l in lines:
            f = l.decode('utf-8', 'replace').split('\t')
            if hdr is None: hdr = {k: i for i, k in enumerate(f)}; continue
            if len(f) < len(hdr): continue
            n += 1; cid = f[hdr['client_id']]
            d = C.setdefault(cid, [0, collections.Counter(), collections.Counter(), collections.Counter()])
            d[0] += 1; d[1][f[hdr['age']] or '(blank)'] += 1; d[2][f[hdr['gender']] or '(blank)'] += 1; d[3][f[hdr['accents']] or '(blank)'] += 1
            for s in inv.get(norm(f[hdr['sentence']]), ()): M[s][cid] += 1
res = {}
for s in ids:
    top = M[s].most_common(3)
    if not top: res[s] = {'match': None}; continue
    cid, k = top[0]; d = C[cid]
    res[s] = {'client12': cid[:12], 'sentences_matched': k, 'v2_sentences': len(SENT[s]),
              'runner_up_matches': [m for _, m in top[1:]], 'cv17_validated_clips': d[0],
              'cv17_age': dict(d[1]), 'cv17_gender': dict(d[2]), 'cv17_accents': dict(d[3])}
    pass
json.dump({'source': URL, 'rows_read': n, 'retrieved': time.strftime('%Y-%m-%d'), 'speakers': res}, open(OUT, 'w'), indent=1)
