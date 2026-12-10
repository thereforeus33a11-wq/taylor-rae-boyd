"""VCTK Corpus 0.92 (CSTR, University of Edinburgh; CC BY 4.0): fetch ONLY chosen members of the remote zip by range requests.
  dl-env python -I vctk_fetch.py meta  OUT_DIR              -> names.txt, archive_head.json, speaker-info.txt, README/licence texts
  dl-env python -I vctk_fetch.py spk   OUT_DIR p345:all p311:all p226:40 ...   -> wav48_silence_trimmed/<spk>/*_mic1.flac + txt/<spk>/*.txt
(spk:all[:mic] = every file of that speaker; spk:N[:mic] = the first N files from sentence 025 on; mic = mic1 (default), mic2 or both). sha256 of every member in members_sha256.tsv."""
import concurrent.futures as cf, hashlib, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zipremote import RemoteZip
URL = 'https://datashare.ed.ac.uk/server/api/core/bitstreams/535f4286-e54c-4038-838c-a02285e32cb2/content'   # VCTK-Corpus-0.92.zip (DataShare 10283/3443), 11747302977 bytes, MD5 8a6ba2946b36fcbef0212cad601f4bfa
mode, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
rz = RemoteZip(URL)
names = sorted(rz.info)
print('archive', rz.f.size, 'bytes,', len(names), 'members,', round(time.time() - t0, 1), 's for the directory', flush=True)


def save(name):
    b = rz.read(name)
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(b)
    return name, len(b), hashlib.sha256(b).hexdigest()


if mode == 'meta':
    open(f'{OUT}/names.txt', 'w').write('\n'.join(names) + '\n')
    json.dump({'url': URL, 'resolved_url': rz.f.url, 'size_bytes': rz.f.size, 'headers': rz.f.headers, 'n_members': len(names),
               'checked_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}, open(f'{OUT}/archive_head.json', 'w'), indent=1)
    want = [n for n in names if not n.endswith('/') and ('/' not in n.strip('/') or n.count('/') <= 1) and not n.lower().endswith(('.flac', '.wav'))
            and rz.info[n].file_size < 5_000_000]
    want = [n for n in want if re.search(r'(speaker|readme|licen|copying|update|log)', n, re.I) or n.lower().endswith('.txt')]
else:
    want = []
    for arg in sys.argv[3:]:
        spk, k, mic = (arg.split(':') + ['mic1'])[:3]
        mics = ['mic1', 'mic2'] if mic == 'both' else [mic]
        fl = []
        for mc in mics:
            f1 = sorted(n for n in names if re.search(rf'wav48_silence_trimmed/{spk}/{spk}_\d+_{mc}\.flac$', n))
            if k != 'all':
                f1 = [n for n in f1 if int(re.search(r'_(\d+)_mic', n).group(1)) >= 25][:int(k)]
            fl += f1
        ids = {re.search(r'_(\d+)_mic', n).group(1) for n in fl}
        tx = [n for n in names if re.search(rf'txt/{spk}/{spk}_\d+\.txt$', n) and re.search(r'_(\d+)\.txt$', n).group(1) in ids]
        print(spk, mics, len(fl), 'flac', len(tx), 'txt', flush=True)
        want += fl + tx
rows = []
with cf.ThreadPoolExecutor(6) as ex:
    for i, r in enumerate(ex.map(save, want)):
        rows.append(r)
        if i % 100 == 0: print(i, '/', len(want), round(time.time() - t0, 1), 's', flush=True)
with open(f'{OUT}/members_sha256.tsv', 'a') as f:
    for n, sz, h in rows: f.write(f'{n}\t{sz}\t{h}\n')
print('saved', len(rows), 'members,', round(sum(r[1] for r in rows) / 1e6, 1), 'MB,', round(time.time() - t0, 1), 's; VCTK-FETCH-DONE', flush=True)
