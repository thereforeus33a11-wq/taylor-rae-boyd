"""Scan GLOBE_V3 parquet shards (pinned revision) for given sentences, reading only small text columns.
Usage: python -I v3scan.py <targets.json (list of sentences)> <out.json> [threads]"""
import sys, io, re, json, requests, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V3/resolve/0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72/'
COLS = ['predicted_age', 'predicted_gender', 'common_voice_path', 'common_voice_sentence', 'common_voice_age', 'common_voice_gender', 'common_voice_accents']
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-\s]+', ' ', s.lower())).strip()
targets = {norm(t) for t in json.load(open(sys.argv[1]))}

class F(io.RawIOBase):
    def __init__(self, url):
        self.s = requests.Session()
        r = self.s.head(url, allow_redirects=True, timeout=60); r.raise_for_status()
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
        for k in range(4):
            try:
                r = self.s.get(self.url, headers={'Range': f'bytes={self.pos}-{end}'}, timeout=120); r.raise_for_status(); break
            except Exception:
                if k == 3: raise
        b = r.content; self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf)); buf[:len(b)] = b; return len(b)

def scan(shard):
    pf = pq.ParquetFile(F(BASE + shard), pre_buffer=True)
    t = pf.read(columns=COLS).to_pylist()
    hits = []
    for i, r in enumerate(t):
        if norm(r['common_voice_sentence'] or '') in targets:
            r['shard'] = shard; r['row'] = i; hits.append(r)
    return shard, len(t), hits

shards = [f'data/train-{i:05d}-of-00181.parquet' for i in range(181)] + [f'data/dev-{i:05d}-of-00003.parquet' for i in range(3)] + [f'data/test-{i:05d}-of-00003.parquet' for i in range(3)]
out, done, rows = [], 0, 0
with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 16) as ex:
    for shard, n, hits in ex.map(scan, shards):
        done += 1; rows += n; out += hits
        if done % 20 == 0: print('shards', done, 'rows', rows, 'hits', len(out), flush=True)
json.dump({'rows_scanned': rows, 'shards': len(shards), 'hits': out}, open(sys.argv[2], 'w'), indent=1)
print('done rows', rows, 'hits', len(out))
