"""Extract AMI speaker FEE060 (CC BY 4.0, age 21 at collection, anonymous) non-overlapped segments from the verified
parquet (untrusted download; run with python -I). Writes build_blend/fee060/clips/f_NNN.wav (16 kHz, source rate) + meta.json.
Privacy: skip any line that gives a name. Keep 1.5-15 s segments with no clipping."""
import io, json, os, re, sys, hashlib
import numpy as np, soundfile as sf, pyarrow.parquet as pq
B = '/workspace/taylor/voice9/build_blend'
W = json.load(open(f'{B}/scripts/fee060_want.json'))
want = {s['audio_id']: s for s in W['segments']}
pf = pq.ParquetFile(f'{B}/dl_ami/train-00017-of-00042.parquet')
out = f'{B}/fee060/clips'; os.makedirs(out, exist_ok=True)
namey = re.compile(r"MY NAME|I'M [A-Z]+ AND|I AM [A-Z]+ AND|CALL ME|THIS IS [A-Z]+ (SPEAKING|HERE)")
meta = []; k = 0
for g in range(pf.num_row_groups):
    tb = pf.read_row_group(g, columns=['audio_id', 'speaker_id', 'audio', 'text'])
    d = tb.to_pydict()
    for aid, spk, au, txt in zip(d['audio_id'], d['speaker_id'], d['audio'], d['text']):
        if aid not in want or spk != 'FEE060': continue
        x, sr = sf.read(io.BytesIO(au['bytes']), dtype='float32')
        if x.ndim > 1: x = x.mean(1)
        dur = len(x) / sr
        why = []
        if not 1.5 <= dur <= 15: why.append('duration')
        if namey.search((txt or '').upper()): why.append('name')
        if float(np.mean(np.abs(x) > 0.98)) > 0.001: why.append('clip')
        n = int(0.03 * sr); fr = x[:len(x) // n * n].reshape(-1, n)
        db = 10 * np.log10(np.mean(fr ** 2, 1) + 1e-12)
        snr = float(np.percentile(db, 95) - np.percentile(db, 10))
        rec = {'audio_id': aid, 'row_group': g, 'meeting': want[aid]['meeting'], 'begin': want[aid]['begin'], 'end': want[aid]['end'],
               'text': txt, 'sr': sr, 'dur': round(dur, 2), 'snr_db': round(snr, 1), 'sha256_segment_bytes': hashlib.sha256(au['bytes']).hexdigest()}
        if why:
            rec['skipped'] = why
        else:
            fn = f'f_{k:03d}.wav'; k += 1
            sf.write(f'{out}/{fn}', x, sr, subtype='PCM_16'); rec['file'] = fn
        meta.append(rec)
json.dump({'speaker': 'FEE060', 'source': 'AMI Meeting Corpus, ihm, ' + W['parquet'], 'lfs_sha256': W['lfs_sha256'],
           'licence': 'CC BY 4.0', 'clips': meta}, open(f'{B}/fee060/meta.json', 'w'), indent=1)
kept = [m for m in meta if 'file' in m]
print('kept', len(kept), 'sec', round(sum(m['dur'] for m in kept), 1), 'skipped', len(meta) - len(kept))
print('EXTRACT-DONE')
