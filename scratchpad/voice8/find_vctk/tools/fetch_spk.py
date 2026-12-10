"""Fetch a few parquet row groups for one VCTK speaker (HF mirror sanchit-gandhi/vctk), measure each
utterance (mic1 + mic2), keep the chosen utterances' original FLAC bytes. Usage: fetch_spk.py <spk> <outdir>"""
import sys, io, json, hashlib, zlib, datetime
import os as _o; sys.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from rzip import RangeFile
import pyarrow.parquet as pq, soundfile as sf, numpy as np
from feats import measure

spk, outdir = sys.argv[1], sys.argv[2]
import os
os.makedirs(f'{outdir}/{spk}', exist_ok=True)
meta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meta')
rgs = [r for r in json.load(open(f'{meta}/parquet_rowgroups.json')) if r[4] <= spk <= r[5]]
files = {p: oid for p, s, oid in json.load(open(f'{meta}/parquet_files.json'))}
# first row group (holds text 001-050: elicitation paragraph + rainbow passage) + 3 spread out
pick = sorted(set([0, len(rgs) // 3, (2 * len(rgs)) // 3, len(rgs) - 1]))
rows = []
pfs = {}
for i in pick:
    path, g = rgs[i][0], rgs[i][1]
    if path not in pfs:
        rf = RangeFile('https://huggingface.co/datasets/sanchit-gandhi/vctk/resolve/main/' + path)
        pfs[path] = (rf, pq.ParquetFile(io.BufferedReader(rf, buffer_size=1 << 20)))
    rf, pf = pfs[path]
    t = pf.read_row_group(g, columns=['speaker_id', 'audio', 'file', 'text', 'text_id', 'age', 'gender', 'accent', 'region'])
    for r in t.to_pylist():
        if r['speaker_id'] != spk: continue
        b = r['audio']['bytes']
        fn = r['file'].split('/')[-1]
        mic = 'mic2' if fn.endswith('_mic2.flac') else 'mic1'
        y, sr = sf.read(io.BytesIO(b), dtype='float32')
        m = measure(y, sr) if mic == 'mic2' else {'dur': len(y) / sr}
        # low-frequency rumble share (<60 Hz) as % of energy, and noise floor in quietest 10% of 20 ms frames
        n = int(0.02 * sr); fr = y[:len(y) // n * n].reshape(-1, n)
        rms = np.sqrt((fr ** 2).mean(1) + 1e-12); m['floor_dbfs'] = float(20 * np.log10(np.percentile(rms, 10)))
        S = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / sr)
        m['lf60_pct'] = float(100 * S[f < 60].sum() / S.sum())
        m['peak'] = float(np.abs(y).max())
        rows.append(dict(file=fn, src_path='wav48_silence_trimmed/%s/%s' % (spk, fn), mic=mic, text=r['text'], text_id=r['text_id'],
                         age=r['age'], gender=r['gender'], accent=r['accent'], region=r['region'], sr=sr,
                         crc32=format(zlib.crc32(b) & 0xffffffff, '08x'), sha256=hashlib.sha256(b).hexdigest(), nbytes=len(b),
                         shard=path, shard_lfs_sha256=files[path], row_group=g, **m))
        # keep all mic2 + mic1 bytes in memory only for now
        rows[-1]['_b'] = b
    print(spk, path, g, 'rows so far', len(rows), 'bytes fetched', rf.nbytes, flush=True)

# choose utterances: lively + clean (mic2)
m2 = [r for r in rows if r['mic'] == 'mic2' and 'f0_sd_st' in r and r['dur'] >= 1.8 and r['peak'] < 0.99]
def z(k):
    v = np.array([r[k] for r in m2]); return (v - v.mean()) / (v.std() + 1e-9)
zs, zr, zh = z('f0_sd_st'), z('f0_range_st'), z('hnr')
for r, a, b, c in zip(m2, zs, zr, zh):
    r['lively'] = float(a + 0.5 * b + 0.3 * c + (0.6 if any(ch in r['text'] for ch in '?!') else 0) + (0.3 if r['dur'] > 3 else 0))
m2.sort(key=lambda r: -r['lively'])
chosen, tot = [], 0.0
for r in m2:
    if tot >= 25.0: break
    if int(r['text_id']) <= 24: continue  # same-text passages go to the comparison file instead
    chosen.append(r); tot += r['dur'] + 0.35
same = sorted([r for r in rows if r['mic'] == 'mic2' and 1 <= int(r['text_id']) <= 24], key=lambda r: int(r['text_id']))
keep = {r['file'] for r in chosen}
# same-text comparison: elicitation paragraph + start of rainbow passage, concatenated in memory, ~25 s
seg, tot2 = [], 0.0
for r in same:
    if tot2 >= 24.0: break
    y, sr = sf.read(io.BytesIO(r['_b']), dtype='float32'); seg += [y, np.zeros(int(0.3 * sr), np.float32)]; tot2 += r['dur'] + 0.3
if seg:
    from scipy.signal import resample_poly
    sf.write(f'{outdir}/{spk}/sametext_raw24k.flac', resample_poly(np.concatenate(seg), 1, 2).astype(np.float32), 24000, subtype='PCM_16')
for r in rows:
    if r['file'] in keep:
        p = f'{outdir}/{spk}/{r["file"]}'
        open(p, 'wb').write(r['_b'])
    del r['_b']
json.dump(dict(spk=spk, retrieved=datetime.date.today().isoformat(), row_groups=[[rgs[i][0], rgs[i][1]] for i in pick],
               n_rowgroups_total=len(rgs), rows=rows, chosen=[r['file'] for r in chosen], same_text=[r['file'] for r in same]),
          open(f'{outdir}/{spk}/fetch.json', 'w'), indent=1)
print(spk, 'done', len(rows), 'chosen', len(chosen), round(tot, 1), 's; same-text', len(same))
