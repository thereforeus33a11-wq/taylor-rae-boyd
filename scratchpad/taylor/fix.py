"""One-image touch-up: python fix.py <in.png> <out-prefix> "<prompt>" model[:n] ..."""
import sys, os, json, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import b64, call
src, prefix, prompt, jobs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
img = [b64(src, 2048)]
work = [(m.partition(":")[0], k) for m in jobs for k in range(int(m.partition(":")[2] or 1))]
def run(mk):
    m, k = mk
    data, err, dt, _ = call(m, img, prompt, "auto", "2K")
    out = f"{prefix}__{m}__{k}.png"
    if data: open(out, "wb").write(data)
    return {"model": m, "out": out if data else None, "err": err, "secs": round(dt, 1)}
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(run, work): print(json.dumps(r), flush=True)
