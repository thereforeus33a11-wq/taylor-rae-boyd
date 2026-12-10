"""feet_stage2.py: split the boot underlayers into jeans_ankles, socks and skin_feet, using the bare-feet edit.
The bare-feet edit is made on the stage-1 picture (boots off, socks on); the pixels it changes are the sock region.
  jeans_ankles_<s>: stage-1 pixels outside the sock region (jeans down to the hem; it also paints the background over
                    the jeans layer's old soft-edge pixels under the boot collar)
  socks_<s>:        stage-1 pixels in the sock region, grown 3 px up under the hem
  skin_feet_<s>:    the bare-feet picture in the changed region, grown 3 px under the hem, skin colour matched to his
                    leg skin (median of his skin seen through the rips), edge against the background unmixed
usage: python3 feet_stage2.py --side R --model ../under/feet_R/feet_try1.png --model_box 424,1880,752,2400 --out ../under/feet_R"""
import argparse, json, os
import numpy as np, cv2
import ulib, edit_in_mask as em, under_fill as uf
ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True); ap.add_argument('--model', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--model_box', required=True); ap.add_argument('--thr', type=float, default=28)
a = ap.parse_args()
L = ulib.Layers()
S = a.side
z = np.load(os.path.join(a.out, 'stage1.npz'))
box = tuple(int(v) for v in z['box']); x0, y0, x1, y1 = box
rgb1, a1, M, C1 = z['rgb'], z['a'], z['M'], z['off']
mb = tuple(int(v) for v in a.model_box.split(','))
F = np.zeros_like(C1) + L.bg
F[mb[1] - y0:mb[3] - y0, mb[0] - x0:mb[2] - x0] = em.load_model(a.model, mb)
K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
# changed region (inside the boot mask only)
d = np.abs(F - C1).max(2)
ch = (d > a.thr) & M
ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_CLOSE, K(3)) > 0
ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_OPEN, K(2)) > 0
n, lab, st, _ = cv2.connectedComponentsWithStats(ch.astype(np.uint8), connectivity=8)
big = np.argmax(st[1:, cv2.CC_STAT_AREA]) + 1
ch = lab == big
ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_CLOSE, K(6)) > 0
# fill holes
ff = ch.astype(np.uint8).copy(); h, w = ff.shape
mask = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, mask, (0, 0), 1)
ch = ch | (ff == 0)
ch &= M
# the sock region = changed pixels that are figure in stage 1; the skin region = changed pixels that are figure in F
fig1 = a1 > 0.5
sock_reg = ch & fig1
under_hem = cv2.dilate(ch.astype(np.uint8), K(3)) > 0
# ---- skin_feet: colour-match the bare foot to his leg skin
r = L.rgba('skin_rips'); ra = r[..., 3] == 255
target = np.median(r[..., :3][ra].astype(np.float64), 0)
skin_px = ch & (F[..., 0] - F[..., 2] > 15) & (uf.luma(F) > 120)
src_med = np.median(F[skin_px], 0)
gain = np.clip(target / src_med, 0.80, 1.15)
Fm = np.clip(F * gain, 0, 255)
# his line colour on the feet: the model's outline (thin, red-pink) is mapped onto his finger outline colour
# (#532421, measured on his bare fingers), by darkness: the darkest line pixel -> his line colour, skin unchanged
LINE = np.array([0x53, 0x24, 0x21], np.float64)
lum_m = uf.luma(Fm)
skin_l = np.median(lum_m[skin_px])
line_l = np.percentile(lum_m[ch], 1.5)
t = np.clip((lum_m - line_l) / max(skin_l - 25 - line_l, 1), 0, 1)
lw = (ch & (lum_m < skin_l - 25))
Fm = np.where(lw[..., None], LINE * (1 - t[..., None]) + Fm * t[..., None], Fm)
# background inside the region becomes transparent; edge unmixed against the background
reg_f = under_hem & M
rgb_f, a_f = em.unmix_bg(Fm, L.bg, reg_f)
# under the hem (outside ch) keep only skin-like pixels (the bare leg continuing up under the jeans)
upper = reg_f & ~ch
a_f[upper & ~((Fm[..., 0] - Fm[..., 2] > 10) & (uf.luma(Fm) > 100))] = 0
a_f[~reg_f] = 0
# ---- socks: stage-1 pixels in the sock region, grown under the hem (stage-1 colour there)
reg_s = (cv2.dilate(sock_reg.astype(np.uint8), K(3)) > 0) & M & fig1
rgb_s, a_s = rgb1.copy(), np.where(reg_s, a1, 0.0)
# ---- jeans_ankles: stage-1 pixels outside the sock region (incl. its background paint over old edge pixels)
reg_j = M & ~sock_reg & ~(ch & ~fig1)
rgb_j, a_j = rgb1.copy(), np.where(reg_j, a1, 0.0)


def full(rgb, al):
    lay = np.zeros((L.H, L.W, 4), np.uint8)
    s = lay[y0:y1, x0:x1]
    m = al > 0
    s[m, :3] = np.clip(np.round(rgb[m]), 0, 255)
    s[m, 3] = np.clip(np.round(al[m] * 255), 0, 255)
    return lay


J, So, Fe = full(rgb_j, a_j), full(rgb_s, a_s), full(rgb_f, a_f)
names = {'jeans_ankles_' + S: J, 'socks_' + S: So, 'skin_feet_' + S: Fe}
# the jeans part is drawn with the boots on too: the boot's soft edge is solved again over it (dressed stays exact)
newb, nchg = uf.reunmix(L, ['boots_' + S], {'jeans_ankles_' + S: (L.parts['jeans_ankles_' + S]['z'], J)}, box)
L.cache['boots_' + S] = newb['boots_' + S]
names['boots_' + S] = newb['boots_' + S]
md = {}
for nm, lay in names.items():
    sub = 'reunmixed' if nm.startswith('boots_') else ''
    md[nm] = ulib.save_rgba(os.path.join(a.out, sub, nm + '.png'), lay)
zs = {nm: L.parts[nm]['z'] for nm in names}
os.makedirs(os.path.join(a.out, 'reunmixed'), exist_ok=True)
others = [n for n in L.built() if n != 'boots_' + S]
dressed_new, _ = ulib.composite(L, L.built(), extra={'jeans_ankles_' + S: (zs['jeans_ankles_' + S], J)}, box=box)
socks_on, _ = ulib.composite(L, others, extra={'jeans_ankles_' + S: (zs['jeans_ankles_' + S], J), 'socks_' + S: (zs['socks_' + S], So)}, box=box)
bare, _ = ulib.composite(L, others, extra={'jeans_ankles_' + S: (zs['jeans_ankles_' + S], J), 'skin_feet_' + S: (zs['skin_feet_' + S], Fe)}, box=box)
np.savez_compressed(os.path.join(a.out, 'stage2.npz'), socks_on=socks_on, bare=bare, dressed=dressed_new, ch=ch, M=M)
ulib.up(np.concatenate([dressed_new, socks_on, bare], 1), 1).save(os.path.join(a.out, 'states_1x.png'))
rep = dict(boots_px_resolved=int(nchg), box=box, changed_px=int(ch.sum()), sock_px=int(sock_reg.sum()), skin_gain=np.round(gain, 4).tolist(),
           skin_target=np.round(target, 1).tolist(), skin_src_median=np.round(src_med, 1).tolist(),
           dressed_with_jeans_ankles_vs_jpg=ulib.diffstat(dressed_new, L.src[y0:y1, x0:x1]), md5=md)
json.dump(rep, open(os.path.join(a.out, 'stage2.json'), 'w'), indent=1)
print(json.dumps(rep))
