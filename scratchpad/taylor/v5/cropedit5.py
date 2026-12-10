"""Edit one crop of an image with Venice models; extra reference images via env REFS (comma-separated).
python v5/cropedit5.py <src> x0 y0 x1 y1 <ratio> <prompt.txt> <tag> model[:n] ...  -> $CEDIR/<tag>__<model>__<k>.png (resized to crop size)
env: CEDIR (default v5/ce), UPS (upscale factor, default 2), REFS."""
import sys, os, io, json, base64, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gen import call, b64
from PIL import Image
src, x0, y0, x1, y1, ratio, pf, tag = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6], sys.argv[7], sys.argv[8]
jobs = sys.argv[9:]
D = os.environ.get("CEDIR", "v5/ce"); os.makedirs(D, exist_ok=True)
crop = Image.open(src).convert("RGB").crop((x0, y0, x1, y1))
u = float(os.environ.get("UPS", "2"))
up = crop.resize((int(crop.width * u), int(crop.height * u)), Image.LANCZOS)
buf = io.BytesIO(); up.save(buf, "PNG"); imgs = [base64.b64encode(buf.getvalue()).decode()]
imgs += [b64(p) for p in os.environ.get("REFS", "").split(",") if p]
prompt = open(pf).read().strip()
work = [(j.partition(":")[0], k) for j in jobs for k in range(int(j.partition(":")[2] or 1))]
def run(mk):
    m, k = mk
    out = f"{D}/{tag}__{m}__{k}.png"
    while os.path.exists(out): k += 10; out = f"{D}/{tag}__{m}__{k}.png"
    data, err, dt, n = call(m, imgs, prompt, ratio, "2K")
    if data:
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im.resize(crop.size, Image.LANCZOS).save(out)
    rec = {"tag": tag, "model": m, "out": out if data else None, "err": (err or "")[:200], "secs": round(dt, 1), "inputs": n}
    open(f"{D}/log.jsonl", "a").write(json.dumps(rec) + "\n")
    return rec
with cf.ThreadPoolExecutor(10) as ex:
    for r in ex.map(run, work): print(json.dumps(r), flush=True)
