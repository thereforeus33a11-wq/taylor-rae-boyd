"""Read rows of a GLOBE_V3 parquet shard (pinned revision) over HTTP range requests.
Prints speaker_id, labels, transcript and the sha256 of the stored FLAC; optionally saves the FLAC bytes.
Usage: python -I rows.py <shard path in repo> <out_dir or -> <row> [<row> ...]"""
import sys, io, os, hashlib, requests, pyarrow.parquet as pq

BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V3/resolve/0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72/'
S = requests.Session()


class F(io.RawIOBase):
    def __init__(self, url):
        r = S.head(url, allow_redirects=True, timeout=60); r.raise_for_status()
        self.url, self.size, self.pos = r.url, int(r.headers['Content-Length']), 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        r = S.get(self.url, headers={'Range': f'bytes={self.pos}-{end}'}, timeout=300); r.raise_for_status()
        b = r.content; self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf)); buf[:len(b)] = b; return len(b)


shard, out, rows = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
pf = pq.ParquetFile(F(BASE + shard))
md = pf.metadata
starts, acc = [], 0
for i in range(md.num_row_groups):
    starts.append(acc); acc += md.row_group(i).num_rows
cache = {}
for row in rows:
    rg = max(i for i, s in enumerate(starts) if s <= row)
    if rg not in cache:
        cache[rg] = pf.read_row_group(rg, columns=['audio', 'common_voice_age', 'common_voice_gender', 'predicted_age', 'common_voice_sentence', 'common_voice_path']).to_pylist()
    r = cache[rg][row - starts[rg]]
    b = r['audio']['bytes']
    h = hashlib.sha256(b).hexdigest()
    if out != '-':
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, f"{os.path.basename(shard).split('.')[0]}_{row:04d}.audio"), 'wb').write(b)
    print(row, r['common_voice_age'], r['common_voice_gender'], r['predicted_age'], repr(r['common_voice_sentence']), h, flush=True)
