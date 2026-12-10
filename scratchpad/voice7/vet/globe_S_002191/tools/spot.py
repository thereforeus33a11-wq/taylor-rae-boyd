"""Spot-check: read one GLOBE_V2 parquet row group over HTTP range requests and compare stored FLAC bytes with local files.
Usage: python -I spot.py <shard path in repo> <row> <local flac> [<row> <local flac> ...]"""
import sys, io, hashlib, requests, pyarrow.parquet as pq

BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/ff1d667d02492b92f6c019c2c35b2db04e61a077/'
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


shard = sys.argv[1]
pairs = list(zip(sys.argv[2::2], sys.argv[3::2]))
pf = pq.ParquetFile(F(BASE + shard))
md = pf.metadata
starts, acc = [], 0
for i in range(md.num_row_groups):
    starts.append(acc); acc += md.row_group(i).num_rows
for row, local in pairs:
    row = int(row)
    rg = max(i for i, s in enumerate(starts) if s <= row)
    t = pf.read_row_group(rg, columns=['audio', 'speaker_id', 'age', 'gender', 'accent', 'transcript']).to_pylist()
    r = t[row - starts[rg]]
    a = hashlib.sha256(r['audio']['bytes']).hexdigest(); b = hashlib.sha256(open(local, 'rb').read()).hexdigest()
    print(row, r['speaker_id'], r['age'], r['gender'], r['accent'], repr(r['transcript'][:50]), 'match' if a == b else 'MISMATCH', a[:16])
