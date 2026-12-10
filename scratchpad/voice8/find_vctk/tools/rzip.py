"""Random access into a remote (HTTP range) zip, including a zip stored inside a zip."""
import io, sys, zipfile, requests

class RangeFile(io.RawIOBase):
    def __init__(self, url, base=0, size=None, session=None):
        self.s = session or requests.Session()
        self.url = url
        self.base = base
        if size is None:
            r = self.s.head(url, allow_redirects=True, timeout=60)
            r.raise_for_status()
            self.final = r.url
            size = int(r.headers['Content-Length'])
        else:
            self.final = url
        self.size = size
        self.pos = 0
        self.nreq = 0
        self.nbytes = 0
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        if whence == 0: self.pos = off
        elif whence == 1: self.pos += off
        else: self.pos = self.size + off
        return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0: return b''
        a = self.base + self.pos; b = a + n - 1
        for attempt in range(5):
            try:
                r = self.s.get(self.final, headers={'Range': f'bytes={a}-{b}'}, timeout=120)
                if r.status_code in (403, 404) and self.final != self.url:
                    # signed CDN URL may have expired; re-resolve
                    self.final = self.s.head(self.url, allow_redirects=True, timeout=60).url
                    continue
                r.raise_for_status()
                if r.status_code != 206: raise IOError(f'no range support: {r.status_code}')
                data = r.content
                break
            except Exception as e:
                if attempt == 4: raise
        self.nreq += 1; self.nbytes += len(data)
        self.pos += len(data)
        return data
    def readinto(self, buf):
        d = self.read(len(buf)); buf[:len(d)] = d; return len(d)

def open_outer(url):
    f = RangeFile(url)
    return f, zipfile.ZipFile(io.BufferedReader(f, buffer_size=1 << 16))

def open_inner(outer_rf, outer_zip, name):
    info = outer_zip.getinfo(name)
    assert info.compress_type == zipfile.ZIP_STORED, 'inner zip is compressed'
    # local header: 30 bytes + fname + extra
    outer_rf.seek(info.header_offset)
    hdr = outer_rf.read(30)
    nlen = int.from_bytes(hdr[26:28], 'little'); elen = int.from_bytes(hdr[28:30], 'little')
    data_off = info.header_offset + 30 + nlen + elen
    rf = RangeFile(outer_rf.final if False else outer_rf.url, base=data_off, size=info.file_size, session=outer_rf.s)
    rf.final = outer_rf.final
    return rf, zipfile.ZipFile(io.BufferedReader(rf, buffer_size=1 << 16))
