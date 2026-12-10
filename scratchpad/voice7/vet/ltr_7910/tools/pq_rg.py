"""Read one row group of a remote parquet via HTTP range requests.
Lists speaker ids and chapters, saves audio bytes for wanted utterance ids.
Usage: python -I pq_rg.py <url> <row_group> <outdir> <utt_id> [<utt_id> ...]
"""
import io, json, os, ssl, sys, urllib.request, hashlib
from collections import Counter
import pyarrow.parquet as pq

CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")


class HttpFile(io.RawIOBase):
    def __init__(self, url):
        self.pos = 0
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, context=CTX, timeout=60) as r:
            self.size = int(r.headers["Content-Length"])
            self.final = r.geturl()

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.size, self.pos + n) - 1
        req = urllib.request.Request(self.final, headers={"Range": f"bytes={self.pos}-{end}"})
        with urllib.request.urlopen(req, context=CTX, timeout=180) as r:
            data = r.read()
        self.pos += len(data)
        return data

    def readinto(self, b):
        d = self.read(len(b))
        b[: len(d)] = d
        return len(d)


def main():
    url, rg, outdir, want = sys.argv[1], int(sys.argv[2]), sys.argv[3], set(sys.argv[4:])
    os.makedirs(outdir, exist_ok=True)
    f = HttpFile(url)
    pf = pq.ParquetFile(f)
    md = pf.metadata
    print("file_size", f.size, "row_groups", md.num_row_groups, "rows", md.num_rows)
    print("columns", pf.schema_arrow.names)
    t = pf.read_row_group(rg, columns=["speaker_id", "id", "chapter_id"])
    ids = t.column("id").to_pylist()
    print(f"rg{rg} rows", t.num_rows, "speakers", Counter(t.column("speaker_id").to_pylist()).most_common(10))
    print(f"rg{rg} chapters", Counter(t.column("chapter_id").to_pylist()).most_common(10))
    idx = [i for i, u in enumerate(ids) if u in want]
    full = pf.read_row_group(rg, columns=["audio", "id", "text_original", "speaker_id"])
    res = {}
    for i in idx:
        a = full.column("audio")[i].as_py()
        b = a.get("bytes")
        p = os.path.join(outdir, ids[i] + ".bin")
        with open(p, "wb") as fh:
            fh.write(b)
        res[ids[i]] = {
            "speaker_id": full.column("speaker_id")[i].as_py(),
            "text": full.column("text_original")[i].as_py(),
            "bytes_sha256": hashlib.sha256(b).hexdigest(),
            "nbytes": len(b),
        }
    print("wanted found", len(res), "of", len(want))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
