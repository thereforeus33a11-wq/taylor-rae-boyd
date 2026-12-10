"""Read row group 0 of a remote parquet via HTTP range requests.
Lists speaker ids, extracts audio for given utterance ids into outdir.
Usage: python -I pq_check.py <url> <outdir> <utt_id> [<utt_id> ...]
"""
import io, json, os, ssl, sys, urllib.request, hashlib
import pyarrow.parquet as pq

CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")


class HttpFile(io.RawIOBase):
    def __init__(self, url):
        self.url = url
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
        if whence == 0:
            self.pos = off
        elif whence == 1:
            self.pos += off
        else:
            self.pos = self.size + off
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.size, self.pos + n) - 1
        req = urllib.request.Request(self.final, headers={"Range": f"bytes={self.pos}-{end}"})
        with urllib.request.urlopen(req, context=CTX, timeout=120) as r:
            data = r.read()
        self.pos += len(data)
        return data

    def readinto(self, b):
        d = self.read(len(b))
        b[: len(d)] = d
        return len(d)


def main():
    url, outdir, want = sys.argv[1], sys.argv[2], set(sys.argv[3:])
    os.makedirs(outdir, exist_ok=True)
    f = HttpFile(url)
    pf = pq.ParquetFile(f)
    md = pf.metadata
    print("file_size", f.size, "row_groups", md.num_row_groups, "rows", md.num_rows)
    print("schema", pf.schema_arrow)
    t = pf.read_row_group(0, columns=["speaker_id", "id", "chapter_id", "text_original"])
    spk = t.column("speaker_id").to_pylist()
    ids = t.column("id").to_pylist()
    from collections import Counter
    print("rg0 rows", t.num_rows, "speakers", Counter(spk).most_common(10))
    print("rg0 chapters", Counter(t.column("chapter_id").to_pylist()).most_common(10))
    idx = [i for i, u in enumerate(ids) if u in want]
    print("wanted found", [ids[i] for i in idx])
    full = pf.read_row_group(0, columns=["audio", "id", "text_original", "speaker_id"])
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
            "audio_path_field": a.get("path"),
            "bytes_sha256": hashlib.sha256(b).hexdigest(),
            "nbytes": len(b),
            "saved": p,
        }
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
