"""Fetch MLS English (parler-tts/mls_eng) rows of one speaker from given shard/row groups.
python -I mls_fetch.py <out_dir> <spk> <shard> <rg> [<shard> <rg> ...]"""
import fsspec, pyarrow.parquet as pq, sys, ssl, json, os
ctx = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
fs = fsspec.filesystem('http', client_kwargs={'trust_env': True}, ssl=ctx)
outd, spk = sys.argv[1], sys.argv[2]; pairs = list(zip(sys.argv[3::2], sys.argv[4::2]))
d = os.path.join(outd, spk); os.makedirs(d, exist_ok=True); meta = []
for f, rg in pairs:
    url = 'https://huggingface.co/datasets/parler-tts/mls_eng/resolve/main/' + f
    with fs.open(url, 'rb', block_size=2**22) as fh:
        t = pq.ParquetFile(fh).read_row_group(int(rg), columns=['speaker_id', 'book_id', 'original_path', 'begin_time', 'end_time', 'transcript', 'audio_duration', 'audio']).to_pylist()
    for r in t:
        if r['speaker_id'] != spk: continue
        name = os.path.basename(r['audio']['path'] or (r['original_path'] + f"_{r['begin_time']}"))
        ext = os.path.splitext(name)[1] or '.flac'
        fn = f"{spk}_{r['book_id']}_{len(meta):04d}{ext}"
        open(os.path.join(d, fn), 'wb').write(r['audio']['bytes'])
        meta.append({'file': fn, 'book_id': r['book_id'], 'original_path': r['original_path'], 'begin': r['begin_time'], 'end': r['end_time'], 'dur': r['audio_duration'], 'text': r['transcript'], 'shard': f, 'rg': int(rg)})
json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=0)
print(spk, len(meta), round(sum(m['dur'] for m in meta), 1), meta[0]['original_path'] if meta else None)
