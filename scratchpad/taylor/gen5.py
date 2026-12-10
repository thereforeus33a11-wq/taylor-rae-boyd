"""python gen5.py <outdir> <tag> <prompt.txt> <ref1,ref2,...> model[:n] ...  -> <outdir>/<tag>__<model>__<k>.png
env RATIO (default 2:3), RES (default 2K). Venice key is injected by the session proxy; never read here."""
import sys, os, json, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import b64, call
outdir, tag, pf, refs, jobs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(","), sys.argv[5:]
os.makedirs(outdir, exist_ok=True)
prompt = open(pf).read().strip()
imgs = [b64(p, int(os.environ.get("MAXSIDE", "1536"))) for p in refs]
work = [(j.partition(":")[0], k) for j in jobs for k in range(int(j.partition(":")[2] or 1))]
def run(mk):
    m, k = mk
    out = f"{outdir}/{tag}__{m}__{k}.png"
    while os.path.exists(out): k += 10; out = f"{outdir}/{tag}__{m}__{k}.png"
    data, err, dt, n = call(m, imgs, prompt, os.environ.get("RATIO", "2:3"), os.environ.get("RES", "2K"))
    if data: open(out, "wb").write(data)
    rec = {"tag": tag, "model": m, "out": out if data else None, "err": (err or "")[:300], "secs": round(dt, 1), "inputs": n, "chars": len(prompt)}
    open(f"{outdir}/log.jsonl", "a").write(json.dumps(rec) + "\n")
    return rec
with cf.ThreadPoolExecutor(12) as ex:
    for r in ex.map(run, work): print(json.dumps(r), flush=True)
