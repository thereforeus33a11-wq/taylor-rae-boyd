"""Stream-inflate the start of the inner VCTK-Corpus-0.92.zip inside DS_10283_3443.zip and
parse inner local file headers sequentially, saving wanted small files."""
import sys, zlib, struct, requests, zipfile
sys.path.insert(0, '.')
from rzip import open_outer
url = 'https://huggingface.co/datasets/duanyu027/vctk_0.92/resolve/main/DS_10283_3443.zip'
want = set(sys.argv[2:])
outdir = sys.argv[1]
maxbytes = 64 << 20
rf, z = open_outer(url)
info = z.getinfo('VCTK-Corpus-0.92.zip')
rf.seek(info.header_offset); hdr = rf.read(30)
nlen, elen = struct.unpack('<HH', hdr[26:30])
off = info.header_offset + 30 + nlen + elen
s = requests.Session()
r = s.get(rf.final, headers={'Range': f'bytes={off}-{off+maxbytes-1}'}, stream=True, timeout=120)
d = zlib.decompressobj(-15)
buf = b''
pos = 0
names = []
def need(n):
    global buf
    while len(buf) < n:
        chunk = next(it, None)
        if chunk is None: return False
        buf += d.decompress(chunk)
    return True
it = r.iter_content(1 << 16)
while need(30):
    sig, ver, flag, comp, t, dt, crc, csz, usz, nl, el = struct.unpack('<IHHHHHIIIHH', buf[:30])
    if sig != 0x04034b50:
        print('non-local-header sig', hex(sig), 'after', len(names)); break
    if not need(30 + nl + el): break
    name = buf[30:30+nl].decode('utf-8', 'replace')
    extra = buf[30+nl:30+nl+el]
    if flag & 8: print('data descriptor flag set; stop at', name); break
    if csz == 0xFFFFFFFF:
        # zip64 extra
        i = 0
        while i < len(extra):
            hid, hl = struct.unpack('<HH', extra[i:i+4])
            if hid == 1:
                vals = struct.unpack('<' + 'Q'*(hl//8), extra[i+4:i+4+hl])
                usz, csz = vals[0], vals[1]
            i += 4 + hl
    names.append((name, usz, csz, comp))
    if not need(30 + nl + el + csz): break
    data = buf[30+nl+el:30+nl+el+csz]
    base = name.split('/')[-1]
    if name in want or base in want:
        out = zlib.decompress(data, -15) if comp == 8 else data
        assert zlib.crc32(out) & 0xffffffff == crc
        open(f'{outdir}/{base}', 'wb').write(out)
        print('saved', name, len(out), 'crc ok')
    buf = buf[30+nl+el+csz:]
    if len(names) < 12: print(name, usz, csz, comp)
print('entries parsed', len(names))
