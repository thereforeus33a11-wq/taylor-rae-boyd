"""Print schema and row-group layout of one GLOBE_V3 parquet shard (footer only). Usage: python -I v3schema.py <shard>"""
import sys, io, requests, pyarrow.parquet as pq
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
pf = pq.ParquetFile(F(BASE + sys.argv[1]))
print(pf.schema_arrow)
md = pf.metadata; print('rows', md.num_rows, 'rowgroups', md.num_row_groups)
rg = md.row_group(0)
for i in range(rg.num_columns):
    c = rg.column(i); print(c.path_in_schema, c.total_compressed_size)
