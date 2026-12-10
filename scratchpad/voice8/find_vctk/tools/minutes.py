"""Exact minutes per speaker from FLAC STREAMINFO of every mic1 file in the independent mirror
meritondd/vctk-data VCTK-Corpus-mic1.zip (range reads, ~300 bytes per file). Usage: minutes.py out.json spk..."""
import sys, io, json, zlib, struct, threading, requests
sys.path.insert(0, sys.path[0])
from rzip import open_outer
import concurrent.futures as cf
out, spks = sys.argv[1], sys.argv[2:]
url = 'https://huggingface.co/datasets/meritondd/vctk-data/resolve/main/VCTK-Corpus-mic1.zip'
rf, z = open_outer(url)
final = rf.final
tl = threading.local()
def sess():
    if not hasattr(tl, 's'): tl.s = requests.Session()
    return tl.s
def dur(info):
    a = info.header_offset; b = a + 30 + len(info.filename.encode()) + 64 + 400
    for k in range(4):
        try:
            r = sess().get(final, headers={'Range': f'bytes={a}-{b}'}, timeout=60); r.raise_for_status(); d = r.content; break
        except Exception:
            if k == 3: raise
    nl, el = struct.unpack('<HH', d[26:30]); p = d[30 + nl + el:]
    raw = zlib.decompressobj(-15).decompress(p) if info.compress_type == 8 else p
    assert raw[:4] == b'fLaC', info.filename
    si = raw[8:8 + 34]
    sr = (si[10] << 12 | si[11] << 4 | si[12] >> 4)
    ns = ((si[13] & 0x0F) << 32) | struct.unpack('>I', si[14:18])[0]
    return ns / sr
res = {}
for spk in spks:
    infos = [i for i in z.infolist() if i.filename.startswith(f'wav48_silence_trimmed/{spk}/') and i.filename.endswith('.flac')]
    with cf.ThreadPoolExecutor(6) as ex:
        ds = list(ex.map(dur, infos))
    res[spk] = {'n_files_mic1': len(infos), 'minutes': round(sum(ds) / 60, 2), 'mean_utt_s': round(sum(ds) / len(ds), 2),
                'crc32': {i.filename.split('/')[-1]: format(i.CRC, '08x') for i in infos}}
    print(spk, len(infos), res[spk]['minutes'], flush=True)
json.dump(res, open(out, 'w'))
