# rig_body.py: the rig's full-body image (ear hoops, helix ball, navel and the face pieces live on body.jpg).
# body/body.png is the display version of his front (fly closed): pixel-identical to the canon in all 10 piece boxes, so the finished
# front's changed pixels are TRANSPLANTED exactly. The figure mask is widened by the new jewellery pixels (else the
# flatten step would shift their edges toward the app's clear colour). Then the rig's own flatten step and JPEG export
# (quality 90, 4:4:4) are re-run on a COPY; writes to a copy of the rig (TAYLOR_RIG_WORK is read).
# usage: python3 rig_body.py --tmp TMPDIR [--front FRONT.png] [--jpg OUT.jpg] [--keep]
import sys, os, json, shutil, subprocess, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pd_common import *
ap = argparse.ArgumentParser(); ap.add_argument('--tmp', required=True); ap.add_argument('--front', default=PD + '/final_proto/front_detailed.png')
ap.add_argument('--jpg', default=None); ap.add_argument('--keep', action='store_true')
a = ap.parse_args()
RH = RIG_WORK; T = safe_out(a.tmp + '/x') and a.tmp
os.makedirs(T + '/body/masks', exist_ok=True); os.makedirs(T + '/repair/work', exist_ok=True)
body = load(RH + '/body/body.png'); canon = load(CANON); front = load(a.front)
fig = np.asarray(Image.open(RH + '/body/masks/figure.png')) > 127
rep = {}
out = body.copy(); newfig = fig.copy(); n = 0
for pid, p in PIECES.items():
    x0, y0, x1, y1 = p['box']
    same = (np.abs(body[y0:y1, x0:x1] - canon[y0:y1, x0:x1]).max(-1) == 0).mean()
    rep[pid] = dict(body_equals_canon=round(float(same), 4))
    if same < 0.99: rep[pid]['skipped'] = 'body.png differs from the canon here: use the repaint route'; continue
    ch = np.abs(front[y0:y1, x0:x1] - canon[y0:y1, x0:x1]).max(-1) > 0
    out[y0:y1, x0:x1][ch] = front[y0:y1, x0:x1][ch]; n += int(ch.sum())
    f = front[y0:y1, x0:x1]; L = luma(f); sat = f.max(-1) - f.min(-1)
    jew = ch & ~((sat < 18) & (L > 150))                    # changed and not background-grey
    newfig[y0:y1, x0:x1] |= ndi.binary_dilation(jew, iterations=1)
rep['transplanted_px'] = n; rep['figure_px_added'] = int((newfig & ~fig).sum())
save(out, T + '/body/body.png')
Image.fromarray((newfig * 255).astype(np.uint8)).save(safe_out(T + '/body/masks/figure.png'))
r = subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'rig', 'flatten_bg_him.py'), T], capture_output=True, text=True)
rep['flatten'] = r.stdout.strip()[-400:] or r.stderr.strip()[-400:]
flat = Image.open(T + '/repair/body_flat.png').convert('RGB')
if a.jpg:
    flat.save(safe_out(a.jpg), quality=90, subsampling=0, optimize=True); rep['jpg'] = a.jpg
# preview: old body.jpg | new flattened body (ears, face, navel) at 3x
from PIL import ImageDraw
old = Image.open(RH + '/rig/body.jpg').convert('RGB')
crops = [(676, 348, 760, 470), (940, 344, 1014, 450), (796, 956, 884, 1014)]
tiles = []
for bx in crops:
    w, h = bx[2] - bx[0], bx[3] - bx[1]
    tiles.append([im.crop(bx).resize((w * 3, h * 3), Image.LANCZOS) for im in (old, flat)])
W = sum(t[0].width + t[1].width + 12 for t in tiles); H = max(t[0].height for t in tiles) + 16
S = Image.new('RGB', (W, H), (28, 28, 30)); d = ImageDraw.Draw(S); x = 0
for t in tiles:
    S.paste(t[0], (x, 16)); d.text((x + 2, 2), 'rig body.jpg now', fill=(200, 200, 200)); x += t[0].width + 4
    S.paste(t[1], (x, 16)); d.text((x + 2, 2), 'detailed + re-flattened', fill=(255, 196, 90)); x += t[1].width + 8
S.save(safe_out(T + '/../rig_body_preview.png'), optimize=True)
if not a.keep:
    shutil.rmtree(T)
print(json.dumps(rep, indent=0))
