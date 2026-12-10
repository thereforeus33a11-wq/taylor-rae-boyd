"""Index AMI IHM parquet files on Hugging Face (edinburghcstr/ami) by meeting/speaker without downloading audio.
Reads only the small metadata columns through HTTP range requests. Output: JSON lines to stdout."""
import json, sys, urllib.request
import fsspec, pyarrow.parquet as pq

API = 'https://huggingface.co/api/datasets/edinburghcstr/ami/tree/main/ihm?recursive=true'
BASE = 'https://huggingface.co/datasets/edinburghcstr/ami/resolve/main/'
want = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None   # meeting prefixes, e.g. ES2008,ES2010

files = json.load(urllib.request.urlopen(API, timeout=60))
fs = fsspec.filesystem('http', client_kwargs={'trust_env': True})
for f in files:
    p = f['path']
    if not p.endswith('.parquet'):
        continue
    url = BASE + p
    try:
        with fs.open(url, 'rb', block_size=1 << 20) as fh:
            pf = pq.ParquetFile(fh)
            t = pf.read(columns=['meeting_id', 'speaker_id', 'begin_time', 'end_time', 'audio_id'])
            rg = [pf.metadata.row_group(i).num_rows for i in range(pf.num_row_groups)]
    except Exception as e:
        print(json.dumps({'file': p, 'error': str(e)[:200]}), flush=True)
        continue
    d = t.to_pydict()
    meets = sorted(set(d['meeting_id']))
    rec = {'file': p, 'size': f.get('size'), 'sha256_lfs': (f.get('lfs') or {}).get('oid'), 'rows': len(d['meeting_id']),
           'row_groups': rg, 'meetings': meets}
    if want is None or any(m[:6] in want for m in meets):
        rec['rows_detail'] = [[i, d['meeting_id'][i], d['speaker_id'][i], round(d['begin_time'][i], 2),
                               round(d['end_time'][i], 2), d['audio_id'][i]] for i in range(len(d['meeting_id']))]
    print(json.dumps(rec), flush=True)
