"""Read only the metadata columns (speaker_id, accent, duration, gender, age) of GLOBE_V2's parquet files over HTTP
range requests, without downloading the audio. Writes one TSV of rows (no audio, no transcripts)."""
import io, sys, json, requests, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
BASE = 'https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/main/'
COLS = ['speaker_id', 'accent', 'duration', 'gender', 'age']
S = requests.Session()

class HttpFile(io.RawIOBase):
    def __init__(self, url):
        r = S.head(url, allow_redirects=True, timeout=60); r.raise_for_status()
        self.url = r.url; self.size = int(r.headers['Content-Length']); self.pos = 0; self.nreq = 0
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
                r = S.get(self.url, headers={'Range': f'bytes={self.pos}-{end}'}, timeout=120); r.raise_for_status(); break
            except Exception:
                if k == 3: raise
        self.nreq += 1; b = r.content; self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf)); buf[:len(b)] = b; return len(b)

def one(path):
    f = HttpFile(BASE + path)
    t = pq.ParquetFile(f).read(columns=COLS)
    rows = t.to_pylist()
    return path, rows, f.nreq

files = [l.strip() for l in open(sys.argv[1]) if l.strip()]
out = open(sys.argv[2], 'w')
with ThreadPoolExecutor(8) as ex:
    for path, rows, nreq in ex.map(one, files):
        split = path.split('/')[-1].split('-')[0]
        for r in rows:
            out.write('\t'.join([split] + [str(r[c]).replace('\t', ' ') for c in COLS]) + '\n')
        print(path, len(rows), 'rows', nreq, 'requests', flush=True)
out.close()
