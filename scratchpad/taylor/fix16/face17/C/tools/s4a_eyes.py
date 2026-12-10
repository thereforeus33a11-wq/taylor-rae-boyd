"""s4a_eyes.py KIND - candidate C: v14's crisp image-right eye (similarity + iris re-centre, eyes_b) and its mirror
pasted into r1's eye positions; r1's soft eyes and brows erased first (Laplace fill from the skin around).

Paste: the opening (white, iris, star) and the liner core come from the v14 patch as they are; the liner's outer
anti-aliasing, lashes and lid crease are un-composited from the patch's own skin (coverage a) and re-composited
over the base skin (out = base (1 - a) + ink a), so no v14 skin tone or seam comes along. The lock stays on top.
Outputs work/s4a_KIND.png, work/s4a_KIND_eyehull.png, work/s4a_KIND_lock.png
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl, eyes_b

WORK = os.path.join(cl.F17, 'C', 'work')
INK = np.array([6.0, 4.0, 4.0])
AX = 799.6


def lock_mask(lab):
    """the big lock between the eyes: the hair component through (815, 225), plus its edge ink."""
    h = np.isin(lab, [2, 13])
    box = np.zeros_like(h)
    box[196:340, 700:840] = True
    lb, n = ndi.label(h & box)
    lock = lb == lb[225, 815]
    ink = (lab == 11) & box
    lock |= ink & ndi.binary_dilation(lock, iterations=3)
    return lock


KEEP_CREASE = False


def patch_parts(P, plab):
    """core (opening + liner core) mask, ink coverage a of everything dark (lashes, crease, liner AA)."""
    Y = cl.luma(P)
    O = np.isin(plab, [5, 6])
    O = ndi.binary_fill_holes(O | (plab == 7)) & ~(plab == 7) | O
    skinlike = (P[..., 0] - P[..., 2] > 35) & (P[..., 0] - P[..., 1] > 12) & (Y > 90)
    O &= ~skinlike
    near = ndi.binary_dilation(np.isin(plab, [5, 6, 7]), iterations=10)
    dark = (Y < 150) & near & ~O & ~np.isin(plab, [2, 13])
    # patch skin estimate: Laplace fill of the non-skin pixels from the skin around
    hole = ndi.binary_dilation(dark | O | (plab == 7), iterations=1)
    known = skinlike & ~hole
    Ps = cl.fill_from(P, hole, known, iters=400, pad=4)
    Ys = cl.luma(Ps)
    a = np.clip((Ys - Y) / np.maximum(Ys - 6.0, 30.0), 0, 1)
    a = np.where(near & ~np.isin(plab, [2, 13]), a, 0)
    strong = ndi.binary_dilation(a > 0.45, iterations=1)
    a = np.where(strong, a, 0)
    # keep only the eye's own ink: parts touching the liner / opening (lashes, wing) and the lid crease
    # (a roughly horizontal mark over the opening); v14's hair strand lines near the eye are dropped
    anchor = ndi.binary_dilation((plab == 7) | O, iterations=2)
    dist = ndi.distance_transform_edt(~((plab == 7) | O))
    lb, n = ndi.label((a > 0.25) & (dist > 2), np.ones((3, 3)))
    ox = np.nonzero(O.any(0))[0]
    keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndi.find_objects(lb)):
        m = lb[sl] == i + 1
        h_, w_ = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        # v14's lid-crease marks read as short double dashes ('=') over the lid at 1x: not kept (KEEP_CREASE)
        if KEEP_CREASE and len(ox) and w_ >= 1.5 * h_ and sl[1].start < ox.max() and sl[1].stop > ox.min():
            keep[i + 1] = True
    kmask = ndi.binary_dilation(keep[lb], iterations=1) | (dist <= 2)
    a = np.where(kmask, a, 0)
    a[a < 0.06] = 0
    core = O | ((plab == 7) & (a > 0.8))
    return core, a, O


def paste(base, lab_b, P, plab, box, protect):
    x0, y0, x1, y1 = box
    sl = (slice(y0, y1), slice(x0, x1))
    core, a, O = patch_parts(P, plab)
    B = base[sl].copy()
    pr = protect[sl]
    comp = B * (1 - a[..., None]) + INK * a[..., None]
    comp = np.where(core[..., None], P, comp)
    keep = ~pr
    out = base.copy()
    out[sl] = np.where(keep[..., None], comp, B)
    hull = np.zeros(base.shape[:2], bool)
    hull[sl] = (core | (a > 0.05)) & keep
    return out, hull


def class_fill(img, lab, hole, iters=900):
    """Fill hole pixels from the class (hair or skin) of their nearest non-hole neighbour, each from its own class."""
    hairc = np.isin(lab, [2, 13])
    skinc = np.isin(lab, [3, 14, 12, 10])
    Y = cl.luma(img)
    known_h = hairc & ~hole & (Y > 120)
    known_s = skinc & ~hole & (Y > 90)
    cls = np.zeros(lab.shape, np.int8)
    cls[known_h] = 1
    cls[known_s] = 2
    _, (iy, ix) = ndi.distance_transform_edt(cls == 0, return_indices=True)
    near_cls = cls[iy, ix]
    out = img.copy()
    hh = hole & (near_cls == 1)
    hs = hole & (near_cls == 2)
    if hh.any():
        out = cl.fill_from(out, hh, known_h, iters=iters, pad=8)
    if hs.any():
        out = cl.fill_from(out, hs, known_s, iters=iters, pad=8)
    return out


def erase_features(img, lab, lock):
    """Fill r1's eyes (white, iris, liner, lashes) and brows (core + soft halo) by class from the fill around."""
    Y = cl.luma(img)
    feat = np.isin(lab, [5, 6, 7])
    lash = ndi.binary_dilation(feat, iterations=4) & (lab == 11)
    hole_e = ndi.binary_dilation(feat | lash, iterations=2)
    brow = lab == 8
    # brow halo: within 5 px of the core, darker than the median of the clean fill around by > 6 levels
    med = ndi.median_filter(np.where(brow, np.nan_to_num(Y), Y), size=15)
    halo = ndi.binary_dilation(brow, iterations=5) & (Y < med - 6) & ~(lab == 11)
    hole_b = ndi.binary_dilation(brow, iterations=2) | halo
    hole = (hole_e | hole_b) & ~lock
    out = class_fill(img, lab, hole)
    return out, hole


if __name__ == '__main__':
    kind = sys.argv[1]
    img = cl.load_rgb(os.path.join(WORK, 's3_%s.png' % kind))
    lab = np.asarray(Image.open(os.path.join(WORK, 's1_%s_labels.png' % kind)))
    v14 = cl.load_rgb(cl.V14[kind])
    l14 = np.asarray(Image.open(os.path.join(cl.F17, 'maps', 'v14_%s_labels.png' % kind)))
    lock = lock_mask(lab)
    clean, hole = erase_features(img, lab, lock)
    P, plab, _, info = eyes_b.build_right_eye_warp(v14, l14)
    box = tuple(info['box'])
    out, hR = paste(clean, lab, P, plab, box, lock)
    Pm, boxm = eyes_b.mirror_patch(P, box, AX)
    plm, _ = eyes_b.mirror_patch(plab, box, AX)
    out, hL = paste(out, lab, Pm, plm, boxm, lock)
    cl.save_rgb(os.path.join(WORK, 's4a_%s.png' % kind), out)
    Image.fromarray(((hR | hL) * 255).astype(np.uint8)).save(os.path.join(WORK, 's4a_%s_eyehull.png' % kind))
    Image.fromarray((lock * 255).astype(np.uint8)).save(os.path.join(WORK, 's4a_%s_lock.png' % kind))
    Image.fromarray((hole * 255).astype(np.uint8)).save(os.path.join(WORK, 's4a_%s_hole.png' % kind))
    print('boxes', box, boxm)
