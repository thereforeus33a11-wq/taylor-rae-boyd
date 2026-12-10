"""Read members of a remote ZIP (zip64 ok) over HTTP range requests, without downloading the archive.
Central directory via zipfile on a seekable HTTP file; each member then fetched with one range request and CRC-checked."""
import io, struct, threading, zipfile, zlib, time
import requests

_tl = threading.local()


def sess():
    if not hasattr(_tl, 's'): _tl.s = requests.Session()
    return _tl.s


class HttpFile(io.RawIOBase):
    def __init__(self, url):
        r = sess().head(url, allow_redirects=True, timeout=60); r.raise_for_status()
        self.url = r.url; self.size = int(r.headers['Content-Length']); self.pos = 0; self.nreq = 0; self.nbytes = 0
        self.headers = {k: v for k, v in r.headers.items() if k.lower() in ('content-length', 'last-modified', 'etag', 'content-type', 'accept-ranges', 'content-disposition')}
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        b = get_range(self.url, self.pos, end)
        self.nreq += 1; self.nbytes += len(b); self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf))
        buf[:len(b)] = b; return len(b)


def get_range(url, a, b):
    for k in range(6):
        try:
            r = sess().get(url, headers={'Range': f'bytes={a}-{b}'}, timeout=300)
            if r.status_code != 206: raise IOError(f'HTTP {r.status_code}')
            if len(r.content) != b - a + 1: raise IOError('short read')
            return r.content
        except Exception:
            if k == 5: raise
            time.sleep(2 + 3 * k)


class RemoteZip:
    def __init__(self, url):
        self.f = HttpFile(url)
        # HttpFile is used for HEAD/size; the directory is read through an exact range-read wrapper
        self.z = zipfile.ZipFile(_Exact(self.f.url, self.f.size))
        self.info = {i.filename: i for i in self.z.infolist()}

    def read(self, name):
        zi = self.info[name]
        a = zi.header_offset
        b = a + 30 + len(zi.filename.encode()) + 4096 + zi.compress_size
        buf = get_range(self.f.url, a, min(b, self.f.size - 1))
        assert buf[:4] == b'PK\x03\x04', 'bad local header'
        n, m = struct.unpack('<HH', buf[26:30])
        s = 30 + n + m
        data = buf[s:s + zi.compress_size]
        assert len(data) == zi.compress_size, 'short member'
        if zi.compress_type == zipfile.ZIP_STORED: out = data
        elif zi.compress_type == zipfile.ZIP_DEFLATED: out = zlib.decompressobj(-15).decompress(data)
        else: raise ValueError(f'compression {zi.compress_type}')
        assert len(out) == zi.file_size and (zlib.crc32(out) & 0xffffffff) == zi.CRC, f'CRC mismatch {name}'
        return out


class _Exact(io.RawIOBase):
    def __init__(self, url, size): self.url, self.size, self.pos = url, size, 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off); return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b''
        end = min(self.size, self.pos + n) - 1
        b = get_range(self.url, self.pos, end); self.pos += len(b); return b
    def readinto(self, buf):
        b = self.read(len(buf)); buf[:len(b)] = b; return len(b)
