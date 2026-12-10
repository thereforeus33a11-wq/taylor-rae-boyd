"""Edit one crop of an image with a Venice model and save results resized back to the crop size.
python cropedit.py <src> x0 y0 x1 y1 <ratio> <prompt.txt> <tag> model[:n] ...  -> v3/ce/<tag>__<model>__<k>.png"""
import sys, os, io, json, base64, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gen import call
from PIL import Image
src, x0, y0, x1, y1, ratio, pf, tag = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6], sys.argv[7], sys.argv[8]
jobs = sys.argv[9:]
crop = Image.open(src).convert("RGB").crop((x0, y0, x1, y1))
up = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
buf = io.BytesIO(); up.save(buf, "PNG"); img = base64.b64encode(buf.getvalue()).decode()
prompt = open(pf).read().strip()
work = [(j.partition(":")[0], k) for j in jobs for k in range(int(j.partition(":")[2] or 1))]
def run(mk):
    m, k = mk
    out = f"{os.environ.get('CEDIR','v3/ce')}/{tag}__{m}__{k}.png"
    while os.path.exists(out): k += 10; out = f"{os.environ.get('CEDIR','v3/ce')}/{tag}__{m}__{k}.png"
    data, err, dt, n = call(m, [img], prompt, ratio, "2K")
    if data:
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im.resize(crop.size, Image.LANCZOS).save(out)
    rec = {"tag": tag, "model": m, "out": out if data else None, "err": (err or "")[:120], "secs": round(dt, 1)}
    open(os.environ.get("CELOG","v3/ce/log.jsonl"), "a").write(json.dumps(rec) + "\n")
    return rec
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(run, work): print(json.dumps(r), flush=True)
