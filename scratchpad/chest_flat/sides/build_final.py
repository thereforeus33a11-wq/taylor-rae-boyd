"""Build the final flat-chest side views + back, with proofs.
Method: deterministic per-row horizontal liquify of the front of the torso
(warp3.run2), soft pec bump b=8 px, hem rows untouched. No generative model used."""
import numpy as np, json, hashlib, shutil, os
from PIL import Image, ImageDraw
from warp import flip, silhouette
from warp4 import run2
import measure as M

ROOT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_flat'
SIDES = ROOT + '/sides'; FINAL = ROOT + '/final'; PROOF = SIDES + '/proof'
os.makedirs(PROOF, exist_ok=True)
F = 1663
B = 8.0
CFG = {
 'hisleft': dict(y_p0=598, y_pe=740, H=(840, 658), y_c=846, y_end=846, scan_x0=560, scan_x1=900,
     b=B, pull=0, x_lim=[(580, 800), (600, 800), (640, 805), (660, 815), (700, 830), (760, 840), (800, 835), (862, 820)]),
 'hisright': dict(y_p0=572, y_pe=714, H=(816, F-987), y_c=817, y_end=817, scan_x0=F-1150, scan_x1=F-800,
     b=B, pull=0, x_lim=[(550, F-862), (600, F-850), (640, F-845), (700, F-840), (760, F-850), (800, F-880), (852, F-900)]),
}
def sha(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]
report = {}
for n, cfg in CFG.items():
    src = SIDES + '/orig/clothed_%s.png' % n
    a8 = np.asarray(Image.open(src).convert('RGB'))
    a = a8.astype(float)
    fr = flip(a) if n == 'hisright' else a
    out, info = run2(cfg, fr)
    if n == 'hisright': out = flip(out)
    o8 = np.round(out).astype(np.uint8)
    dst = FINAL + '/clothed_%s.png' % n
    Image.fromarray(o8).save(dst)
    # ---- proofs
    chg = np.any(o8 != a8, axis=-1)
    ys, xs = np.nonzero(chg)
    box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]  # x0,y0,x1,y1
    big = np.abs(o8.astype(int) - a8.astype(int)).max(-1) > 8
    ys2, xs2 = np.nonzero(big)
    box_big = [int(xs2.min()), int(ys2.min()), int(xs2.max()) + 1, int(ys2.max()) + 1]
    m = Image.fromarray((chg * 255).astype(np.uint8)).convert('RGB')
    d = ImageDraw.Draw(m); d.rectangle(box, outline=(255, 0, 0), width=4)
    m.resize((m.width // 2, m.height // 2)).save(PROOF + '/diffmask_%s.png' % n)
    # crops that must be identical
    H_, W_ = a8.shape[:2]
    crops = {
        'head_face_hair_ears_septum_brow_bites_choker (rows 0..%d, full width)' % (box[1] - 1): (0, 0, W_, box[1]),
        'everything below the edit box (navel skull, waist, hips, butt, jeans, boots; rows %d..end)' % box[3]: (0, box[3], W_, H_),
        'everything behind the edit box (shoulder, sleeve, arm; cols %d..end in the edit rows)' % box[2] if n == 'hisleft'
            else 'everything behind the edit box (shoulder, sleeve, arm; cols 0..%d in the edit rows)' % (box[0] - 1):
            (box[2], box[1], W_, box[3]) if n == 'hisleft' else (0, box[1], box[0], box[3]),
    }
    crop_res = {}
    for k, (x0, y0, x1, y1) in crops.items():
        ca, cb = a8[y0:y1, x0:x1], o8[y0:y1, x0:x1]
        crop_res[k] = dict(box=[x0, y0, x1, y1], sha_before=sha(ca), sha_after=sha(cb), identical=bool(np.array_equal(ca, cb)))
    # before/after chest crop
    cb_box = (box[0] - 40, box[1] - 40, box[2] + 60, box[3] + 40) if n == 'hisleft' else (box[0] - 60, box[1] - 40, box[2] + 40, box[3] + 40)
    bi = Image.fromarray(a8).crop(cb_box); ai = Image.fromarray(o8).crop(cb_box)
    c = Image.new('RGB', (bi.width * 2 + 12, bi.height), (255, 255, 255)); c.paste(bi, (0, 0)); c.paste(ai, (bi.width + 12, 0))
    c.save(PROOF + '/chest_before_after_%s.png' % n)
    # outline overlay
    ov = Image.fromarray(o8).crop(cb_box).convert('RGB'); dd = ImageDraw.Draw(ov)
    g = M.GEO[n]
    def tox(xf): return (F - xf) if n == 'hisright' else xf
    for arr, col in [(a8, (255, 40, 40)), (o8, (0, 200, 0))]:
        fa = flip(arr.astype(float)) if n == 'hisright' else arr.astype(float)
        yy = np.arange(g['A'][0], g['B'][0] + 1)
        cc = silhouette(fa, yy[0], yy[-1] + 1, g['x0'], g['x1'])
        pts = [(tox(x) - cb_box[0], y - cb_box[1]) for x, y in zip(cc, yy) if not np.isnan(x)]
        dd.line(pts, fill=col, width=2)
    (yA, xA), (yB, xB) = g['A'], g['B']
    dd.line([(tox(xA) - cb_box[0], yA - cb_box[1]), (tox(xB) - cb_box[0], yB - cb_box[1])], fill=(40, 80, 255), width=2)
    ov.save(PROOF + '/outline_overlay_%s.png' % n)
    meas = {'before': M.measure(src, n), 'after': M.measure(dst, n)}
    report[n] = dict(size_before=list(a8.shape[1::-1]), size_after=list(o8.shape[1::-1]),
                     changed_pixels=int(chg.sum()), change_box_xyxy=box, change_box_gt8_levels_xyxy=box_big,
                     max_row_shift_px=round(float(info['D'].max()), 1), identical_crops=crop_res, measure=meas,
                     sha_file_before=hashlib.sha256(open(src, 'rb').read()).hexdigest()[:16])
# back view: unchanged copy
src = SIDES + '/orig/clothed_back.png'; dst = FINAL + '/clothed_back.png'
shutil.copyfile(src, dst)
report['back'] = dict(action='copied unchanged (no bust curve at the torso sides)',
    sha_before=hashlib.sha256(open(src, 'rb').read()).hexdigest(), sha_after=hashlib.sha256(open(dst, 'rb').read()).hexdigest())
json.dump(report, open(PROOF + '/report.json', 'w'), indent=1)
print(json.dumps(report, indent=1))
