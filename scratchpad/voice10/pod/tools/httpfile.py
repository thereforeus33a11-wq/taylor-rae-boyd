"""Seekable read-only file over HTTP range requests (from voice6/research/accent_tools/globe_meta.py)."""
import io, requests
S = requests.Session()

class HttpFile(io.RawIOBase):
    def __init__(self, url):
        r = S.head(url, allow_redirects=True, timeout=60); r.raise_for_status()
        self.url = r.url; self.size = int(r.headers['Content-Length']); self.pos = 0; self.nreq = 0; self.nbytes = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        for k in range(5):
            try:
                r = S.get(self.url, headers={'Range': f'bytes={self.pos}-{end}'}, timeout=300); r.raise_for_status()
                b = r.content
                if len(b) != end - self.pos + 1: raise IOError('short read')
                break
            except Exception:
                if k == 4: raise
        self.nreq += 1; self.nbytes += len(b); self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf)); buf[:len(b)] = b; return len(b)
