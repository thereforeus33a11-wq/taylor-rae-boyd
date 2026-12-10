"""Read speaker-info.txt from the official VCTK package without downloading it.

DS_10283_3443.zip holds README.txt and a deflated inner VCTK-Corpus-0.92.zip. This inflates the
inner zip's bytes from the start (range reads, capped) and stops at the local file entry
named .../speaker-info.txt, then inflates that entry.
Usage: python -I vctk_speakerinfo.py OUT_DIR
"""
import hashlib
import os
import struct
import sys
import zlib

import requests

CA = os.environ.get("REQUESTS_CA_BUNDLE") or "/root/.ccr/ca-bundle.crt"
S = requests.Session()
S.verify = CA if os.path.exists(CA) else True
URL = "https://huggingface.co/datasets/duanyu027/vctk_0.92/resolve/main/DS_10283_3443.zip"
CAP = 400 << 20  # compressed bytes cap


def rng(url, a, b):
    r = S.get(url, headers={"Range": f"bytes={a}-{b}"}, timeout=180)
    assert r.status_code == 206, r.status_code
    return r.content


def main():
    out = sys.argv[1]
    url = S.head(URL, allow_redirects=True, timeout=60).url
    # outer central directory says README.txt then VCTK-Corpus-0.92.zip; find the inner local header
    head = rng(url, 0, 1 << 16)
    pos = 0
    start = None
    while pos < len(head) - 30:
        if head[pos:pos + 4] != b"PK\x03\x04":
            pos += 1
            continue
        (ver, flag, meth, t, d, crc, cs, us, nl, el) = struct.unpack("<HHHHHIIIHH", head[pos + 4:pos + 30])
        name = head[pos + 30:pos + 30 + nl].decode("utf-8", "replace")
        if name.endswith("VCTK-Corpus-0.92.zip"):
            start = pos + 30 + nl + el
            print("inner zip local header at", pos, "method", meth, "data at", start, flush=True)
            break
        pos += 30 + nl + el + cs
    assert start is not None
    dec = zlib.decompressobj(-15)
    buf = b""
    fetched = 0
    chunk = 8 << 20
    off = start
    found = None
    while fetched < CAP:
        comp = rng(url, off, off + chunk - 1)
        off += len(comp)
        fetched += len(comp)
        buf += dec.decompress(comp)
        i = buf.find(b"speaker-info.txt")
        if i >= 0:
            j = buf.rfind(b"PK\x03\x04", 0, i)
            (ver, flag, meth, t, d, crc, cs, us, nl, el) = struct.unpack("<HHHHHIIIHH", buf[j + 4:j + 30])
            name = buf[j + 30:j + 30 + nl].decode()
            ds = j + 30 + nl + el
            need = ds + (cs if cs else 1 << 16)
            while len(buf) < need and fetched < CAP:
                comp = rng(url, off, off + chunk - 1)
                off += len(comp)
                fetched += len(comp)
                buf += dec.decompress(comp)
            raw = buf[ds:ds + cs] if cs else buf[ds:]
            data = zlib.decompressobj(-15).decompress(raw) if meth == 8 else raw[:us]
            if crc and zlib.crc32(data) & 0xFFFFFFFF != crc:
                print("CRC MISMATCH", flush=True)
            found = (name, meth, cs, us, crc, data)
            break
        # keep the tail only, to bound memory
        if len(buf) > (64 << 20):
            buf = buf[-(1 << 20):]
    print("compressed bytes fetched", fetched, flush=True)
    if not found:
        print("speaker-info.txt not found within cap", flush=True)
        return
    name, meth, cs, us, crc, data = found
    p = os.path.join(out, "vctk_official_speaker-info.txt")
    open(p, "wb").write(data)
    print("member", name, "method", meth, "crc", hex(crc), "bytes", len(data), "sha256", hashlib.sha256(data).hexdigest(), flush=True)


if __name__ == "__main__":
    main()
