"""python gen2.py <tag> <prompt.txt> <desc.txt|-> <ref1,ref2,...> model[:n] ...  -> v2/<tag>__<model>__<k>.png"""
import sys, os, json, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import b64, call
tag, pf, df, refs, jobs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(","), sys.argv[5:]
prompt = open(pf).read().strip() + ("\n" + open(df).read().strip() if df != "-" else "")
imgs = [b64(p) for p in refs]
work = [(j.partition(":")[0], k) for j in jobs for k in range(int(j.partition(":")[2] or 1))]
def run(mk):
    m, k = mk
    out = f"v2/{tag}__{m}__{k}.png"
    while os.path.exists(out): k += 10; out = f"v2/{tag}__{m}__{k}.png"
    data, err, dt, n = call(m, imgs, prompt, os.environ.get("RATIO", "2:3"), "2K")
    if data: open(out, "wb").write(data)
    rec = {"tag": tag, "model": m, "out": out if data else None, "err": err, "secs": round(dt, 1), "inputs": n, "chars": len(prompt)}
    open("v2/log.jsonl", "a").write(json.dumps(rec) + "\n")
    return rec
with cf.ThreadPoolExecutor(10) as ex:
    for r in ex.map(run, work): print(json.dumps(r), flush=True)
