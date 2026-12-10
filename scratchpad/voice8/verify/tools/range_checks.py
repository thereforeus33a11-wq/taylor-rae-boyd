"""Independent metadata checks by HTTP range reads (no audio decoded, nothing bulk-downloaded).

1. VCTK: speaker_id/age/gender/accent/region columns of the parquet row groups the finder used
   (sanchit-gandhi/vctk), and README.txt + speaker-info.txt from the official package
   DS_10283_3443.zip (HF mirror duanyu027/vctk_0.92).
2. GLOBE_V2: speaker_id/age/gender/accent of the row groups the finder used for S_009193.
3. GLOBE_V3: common_voice_age / common_voice_gender columns of the row group the finder cited.

Usage: python -I range_checks.py OUT_DIR
"""
import hashlib
import io
import json
import os
import sys
import zipfile

import pyarrow.parquet as pq
import requests

CA = os.environ.get("REQUESTS_CA_BUNDLE") or "/root/.ccr/ca-bundle.crt"
S = requests.Session()
S.verify = CA if os.path.exists(CA) else True


class RangeFile(io.RawIOBase):
    def __init__(self, url, block=1 << 20):
        self.url = url
        r = S.head(url, allow_redirects=True, timeout=60)
        r.raise_for_status()
        self.url = r.url
        self.size = int(r.headers["Content-Length"])
        self.pos = 0
        self.block = block
        self.cache = {}
        self.fetched = 0

    def seekable(self):
        return True

    def readable(self):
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

    def _blk(self, i):
        if i not in self.cache:
            a = i * self.block
            b = min(self.size, a + self.block) - 1
            r = S.get(self.url, headers={"Range": f"bytes={a}-{b}"}, timeout=120)
            if r.status_code != 206:
                raise RuntimeError(f"range not honoured: {r.status_code}")
            self.cache[i] = r.content
            self.fetched += len(r.content)
        return self.cache[i]

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = max(0, min(n, self.size - self.pos))
        out = bytearray()
        while n > 0:
            i = self.pos // self.block
            blk = self._blk(i)
            o = self.pos - i * self.block
            chunk = blk[o:o + n]
            out += chunk
            self.pos += len(chunk)
            n -= len(chunk)
        return bytes(out)

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


def rows(url, groups, cols, key=None, keyval=None):
    f = RangeFile(url)
    pf = pq.ParquetFile(f)
    have = [c for c in cols if c in pf.schema_arrow.names]
    out = []
    for g in groups:
        t = pf.read_row_group(g, columns=have).to_pylist()
        out.append({"row_group": g, "n": len(t),
                    "rows": [r for r in t if key is None or r.get(key) == keyval]})
    return {"url": url, "columns": have, "all_columns": pf.schema_arrow.names,
            "bytes_fetched": f.fetched, "groups": out}


def main():
    outd = sys.argv[1]
    res = {}
    # VCTK parquet rows (row groups as recorded by the finder)
    base = "https://huggingface.co/datasets/sanchit-gandhi/vctk/resolve/73ef4ee7d49a6fed4ea1efd65f82b4c95faeb9de/"
    vctk = {
        "p329": [("data/train-00021-of-00027-f383f60da463a5ea.parquet", [28])],
        "p341": [("data/train-00024-of-00027-ed62a50d5dde3ece.parquet", [1])],
    }
    # p339/p299: shards taken from finder records below if present
    prov = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(outd))), "lineup", "LINEUP_PROVENANCE.json")))
    for v in prov["voices"]:
        iid = v["internal_id"]
        if iid in ("vctk_p339", "vctk_p299"):
            rg = v["finder_record"].get("row_groups_read") or []
            if rg:
                vctk[iid.split("_")[1]] = [(rg[0][0], [rg[0][1]])]
    res["vctk_rows"] = {}
    for sp, lst in vctk.items():
        for shard, groups in lst:
            r = rows(base + shard, groups, ["speaker_id", "age", "gender", "accent", "region", "file"],
                     key="speaker_id", keyval=sp)
            summ = {}
            for g in r["groups"]:
                for row in g["rows"]:
                    k = (row.get("age"), row.get("gender"), row.get("accent"), row.get("region"))
                    summ[str(k)] = summ.get(str(k), 0) + 1
            res["vctk_rows"][sp] = {"shard": shard, "groups": groups, "label_counts": summ,
                                    "bytes_fetched": r["bytes_fetched"]}
            print("VCTK", sp, shard, groups, summ, flush=True)

    # VCTK official package README + speaker-info via zip central directory
    zurl = "https://huggingface.co/datasets/duanyu027/vctk_0.92/resolve/main/DS_10283_3443.zip"
    zf = RangeFile(zurl, block=4 << 20)
    outer = zipfile.ZipFile(zf)
    names = outer.namelist()
    res["vctk_zip"] = {"url": zurl, "size": zf.size, "members": names[:20]}
    print("VCTK outer zip", zf.size, names[:10], flush=True)
    inner_name = [n for n in names if n.lower().endswith(".zip")]
    target = outer
    if inner_name and not any(n.endswith("speaker-info.txt") for n in names):
        # nested zip: open the inner zip from the stored member (works only if stored, not deflated)
        info = outer.getinfo(inner_name[0])
        res["vctk_zip"]["inner"] = {"name": inner_name[0], "compress_type": info.compress_type,
                                    "file_size": info.file_size}
        print("inner", inner_name[0], info.compress_type, info.file_size, flush=True)
        if info.compress_type == 0:
            # compute data offset of stored member
            zf.seek(info.header_offset)
            hdr = zf.read(30)
            nlen = int.from_bytes(hdr[26:28], "little")
            elen = int.from_bytes(hdr[28:30], "little")
            start = info.header_offset + 30 + nlen + elen

            class Sub(io.RawIOBase):
                def __init__(s):
                    s.pos = 0
                def seekable(s):
                    return True
                def readable(s):
                    return True
                def tell(s):
                    return s.pos
                def seek(s, off, wh=0):
                    s.pos = off if wh == 0 else (s.pos + off if wh == 1 else info.file_size + off)
                    return s.pos
                def read(s, n=-1):
                    if n is None or n < 0:
                        n = info.file_size - s.pos
                    n = max(0, min(n, info.file_size - s.pos))
                    zf.seek(start + s.pos)
                    d = zf.read(n)
                    s.pos += len(d)
                    return d
                def readinto(s, b):
                    d = s.read(len(b)); b[:len(d)] = d; return len(d)
            target = zipfile.ZipFile(Sub())
            names = target.namelist()
    for want in ("README.txt", "speaker-info.txt"):
        m = [n for n in names if n.endswith(want)]
        if not m:
            print("missing", want, flush=True)
            continue
        b = target.read(m[0])
        p = os.path.join(outd, "vctk_official_" + want)
        open(p, "wb").write(b)
        res["vctk_zip"][want] = {"member": m[0], "sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
        print("VCTK", want, m[0], hashlib.sha256(b).hexdigest(), flush=True)
    res["vctk_zip"]["bytes_fetched"] = zf.fetched

    # GLOBE_V2 rows of S_009193 (row groups as recorded by the finder)
    g2 = "https://huggingface.co/datasets/MushanW/GLOBE_V2/resolve/ff1d667d02492b92f6c019c2c35b2db04e61a077/data/train-00009-of-00164.parquet"
    r = rows(g2, [14, 16, 17], ["speaker_id", "age", "gender", "accent", "transcript"], key="speaker_id", keyval="S_009193")
    c = {}
    for g in r["groups"]:
        for row in g["rows"]:
            k = str((row.get("age"), row.get("gender"), row.get("accent")))
            c[k] = c.get(k, 0) + 1
    res["globe_v2_rows"] = {"url": g2, "label_counts": c, "columns": r["all_columns"], "bytes_fetched": r["bytes_fetched"]}
    print("GLOBE_V2", c, r["all_columns"], flush=True)

    # GLOBE_V3 self-report columns (row group cited by the finder)
    g3 = "https://huggingface.co/datasets/MushanW/GLOBE_V3/resolve/0eb6d96fca5ef8fc01d0bb4dc1721d0c193f1e72/data/train-00101-of-00181.parquet"
    f = RangeFile(g3)
    pf = pq.ParquetFile(f)
    cols = [c for c in pf.schema_arrow.names if c != "audio" and not c.startswith("audio")]
    t = pf.read_row_group(11, columns=cols).to_pylist()
    trs = set()
    for g in r["groups"]:
        for row in g["rows"]:
            trs.add((row.get("transcript") or "").strip().lower())
    match = [x for x in t if (x.get("transcript") or x.get("text") or "").strip().lower() in trs]
    spk = {}
    for x in t:
        spk[x.get("speaker_id")] = spk.get(x.get("speaker_id"), 0) + 1
    # rows of the speaker id(s) that matched the V2 transcripts
    ids = {x.get("speaker_id") for x in match}
    lab = {}
    for x in t:
        if x.get("speaker_id") in ids:
            k = str({k: x.get(k) for k in cols if "age" in k or "gender" in k})
            lab[k] = lab.get(k, 0) + 1
    res["globe_v3"] = {"url": g3, "columns": cols, "rows_in_group": len(t), "speaker_counts_top": sorted(spk.items(), key=lambda z: -z[1])[:5],
                       "v2_transcripts_matched": len(match), "matched_ids": sorted(map(str, ids)), "label_counts_for_matched_ids": lab,
                       "bytes_fetched": f.fetched}
    print("GLOBE_V3", cols, len(t), "matched", len(match), ids, lab, flush=True)
    json.dump(res, open(os.path.join(outd, "range_checks.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
