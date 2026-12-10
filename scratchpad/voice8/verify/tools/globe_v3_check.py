"""Tally Common Voice self-reported labels on GLOBE_V3 shard 101 rows 0-699 and match them to S_009193's GLOBE_V2 transcripts."""
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from range_checks import RangeFile
import pyarrow.parquet as pq
out = sys.argv[1]
def norm(s): return re.sub(r'[^a-z0-9 ]', '', (s or '').lower()).strip()
g2 = "https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/ff1d667d02492b92f6c019c2c35b2db04e61a077/data/train-00009-of-00164.parquet"
f2 = RangeFile(g2); p2 = pq.ParquetFile(f2)
v2 = set()
for g in (14, 16, 17):
    for r in p2.read_row_group(g, columns=['speaker_id', 'transcript']).to_pylist():
        if r['speaker_id'] == 'S_009193': v2.add(norm(r['transcript']))
g3 = "https://huggingface.co/datasets/MushanW/GLOBE_V3/resolve/0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72/data/train-00101-of-00181.parquet"
f3 = RangeFile(g3); p3 = pq.ParquetFile(f3)
cols = ['common_voice_sentence', 'common_voice_path', 'common_voice_age', 'common_voice_gender', 'common_voice_accents', 'predicted_age']
rows = []; base = 0
for g in range(p3.num_row_groups):
    n = p3.metadata.row_group(g).num_rows
    if base > 700: break
    for i, r in enumerate(p3.read_row_group(g, columns=cols).to_pylist()):
        r['_row'] = base + i; rows.append(r)
    base += n
run = [r for r in rows if 11 <= r['_row'] <= 587]
matched = [r for r in run if norm(r['common_voice_sentence']) in v2]
tally = lambda key, L: dict(collections.Counter(str(r.get(key)) for r in L))
res = {'v2_transcripts_S_009193': len(v2), 'v3_rows_11_587': len(run), 'v3_rows_matching_v2_sentences': len(matched),
       'cv_age_on_rows_11_587': tally('common_voice_age', run), 'cv_gender_on_rows_11_587': tally('common_voice_gender', run),
       'cv_accent_on_rows_11_587': tally('common_voice_accents', run), 'predicted_age_on_rows_11_587': tally('predicted_age', run),
       'cv_age_on_matched_rows': tally('common_voice_age', matched),
       'cv_age_rows_0_10_and_588_699': tally('common_voice_age', [r for r in rows if r['_row'] < 11 or r['_row'] > 587]),
       'bytes_fetched': f2.fetched + f3.fetched}
print(json.dumps(res, indent=1))
json.dump(res, open(os.path.join(out, 'globe_v3_check.json'), 'w'), indent=1)
