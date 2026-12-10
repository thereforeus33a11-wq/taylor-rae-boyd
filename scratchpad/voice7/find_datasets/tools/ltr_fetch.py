"""Fetch a few LibriTTS-R utterances per speaker from the HF parquet shards (one row group per speaker).
python -I ltr_fetch.py <index.json> <out_dir> <keep_s> <rank> spk1 spk2 ...
rank: 'lively' prefers utterances with quotes, ! and ?; 'long' prefers long utterances.
Writes <out_dir>/<spk>/<utt id>.wav (original 24 kHz audio bytes) and <out_dir>/<spk>/meta.json."""
import fsspec, pyarrow.parquet as pq, sys, ssl, json, os, io
import concurrent.futures as cf
import soundfile as sf

REPO = 'https://huggingface.co/datasets/mythicinfinity/libritts_r/resolve/main/'
idx = json.load(open(sys.argv[1])); outd = sys.argv[2]; keep_s = float(sys.argv[3]); rank = sys.argv[4]; spks = sys.argv[5:]
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
where = {}
for f, rgs in idx.items():
    if isinstance(rgs, dict): continue
    for i, rg in enumerate(rgs):
        for s, x in rg.items():
            where.setdefault(s, []).append((x['n'], f, i))


def score(t):
    return t.count('"') + 2 * t.count('!') + 2 * t.count('?') + (1 if "'" in t else 0)


def one(spk):
    d = os.path.join(outd, spk)
    if os.path.exists(os.path.join(d, 'meta.json')): return spk, 'cached'
    if spk not in where: return spk, 'not in index'
    n, f, rg = max(where[spk])
    fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
    err = ''
    for a in range(3):
        try:
            with fs.open(REPO + f, 'rb', block_size=2**22) as fh:
                p = pq.ParquetFile(fh)
                t = p.read_row_group(rg, columns=['speaker_id', 'id', 'text_normalized', 'audio']).to_pylist()
            break
        except Exception as e:
            err = str(e)[:200]; t = None
    if t is None: return spk, 'ERR ' + err
    rows = [r for r in t if r['speaker_id'] == spk]
    for r in rows:
        a, sr = sf.read(io.BytesIO(r['audio']['bytes']))
        r['dur'] = len(a) / sr
    rows = [r for r in rows if 2.0 <= r['dur'] <= 20]
    if rank == 'lively': rows.sort(key=lambda r: (-score(r['text_normalized']), -r['dur']))
    elif rank == "narr": rows.sort(key=lambda r: (("\"" in r["text_normalized"]) + ("!" in r["text_normalized"]), -r["dur"]))
    else: rows.sort(key=lambda r: -r["dur"])
    os.makedirs(d, exist_ok=True); meta = {'speaker': spk, 'shard': f, 'row_group': rg, 'rows_in_rg': n, 'utts': []}
    tot = 0.0
    for r in rows:
        if tot >= keep_s: break
        fn = r['id'] + '.wav'
        open(os.path.join(d, fn), 'wb').write(r['audio']['bytes'])
        meta['utts'].append({'file': fn, 'id': r['id'], 'text': r['text_normalized'], 'dur': round(r['dur'], 2)}); tot += r['dur']
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=0)
    return spk, f'ok {len(meta["utts"])} utts {tot:.1f}s'


with cf.ThreadPoolExecutor(6) as ex:
    for spk, msg in ex.map(one, spks):
        print(spk, msg, flush=True)
print('DONE')
