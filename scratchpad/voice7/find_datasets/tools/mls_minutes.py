import fsspec, pyarrow.parquet as pq, sys, ssl, json
import concurrent.futures as cf
idx = json.load(open(sys.argv[1])); spks = sys.argv[2:]
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def one(spk):
    locs = {}
    for f, rgs in idx.items():
        if isinstance(rgs, dict): continue
        for i, (n, a, b) in enumerate(rgs):
            if a == spk or b == spk or (a is not None and b is not None and a < spk < b): locs.setdefault(f, []).append(i)
    fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
    tot = 0.0; n = 0; books = set()
    for f, rgl in locs.items():
        with fs.open('https://huggingface.co/datasets/parler-tts/mls_eng/resolve/main/' + f, 'rb', block_size=2**20) as fh:
            p = pq.ParquetFile(fh)
            t = p.read_row_groups(rgl, columns=['speaker_id', 'audio_duration', 'book_id']).to_pydict()
        for s, d, bk in zip(t['speaker_id'], t['audio_duration'], t['book_id']):
            if s == spk: tot += d; n += 1; books.add(bk)
    return spk, {'mls_rows': n, 'mls_min': round(tot / 60, 1), 'mls_books': len(books), 'shards': len(locs)}
with cf.ThreadPoolExecutor(4) as ex:
    for spk, r in ex.map(one, spks): print(spk, json.dumps(r), flush=True)
