"""skin_mask15: which pixels the v15 retone may touch (RULES_V15 rev 2, section 2.2 and 2.3).

usage:
  import:  from skinmask15 import skin_mask15, hair_mask15
           skin = skin_mask15(img, view, e_target=e)  # bool HxW; then tokens15.retone15(img, skin, view, e)
  CLI:     python3 skinmask15.py <image> <view> [out_prefix]     prints coverage stats, writes <out_prefix>_skin.png / _hair.png
  K4 test: python3 skinmask15.py --k4 <input.png> <output.png> <view>
           fails (exit 1) if any hair pixel (hair mask of the INPUT) changed by more than 1 level (DECISIONS K4).

skin = skin colour  AND NOT hair  AND NOT ink  AND NOT the view's own-colour polygons.
- skin colour: probe.classes skin test (r > 150, r > g > b, r - b > 40) with 0.52 <= G/R <= 0.875. The G/R floor drops the
  red trims, logo, visor, gloves and gem (G/R ~0.25); the ceiling drops lit blonde hair (G/R 0.90-0.91). The blue-grey rim band,
  denim, cuffs, silver, white shirt and flip-flops fail the r > g > b / r - b tests.
- hair (K4: never retoned, never freckled), three parts, dilated 1 px:
  1. region vote: ink (lum < 110, dilated 1 px) cuts the image into regions; a region whose skin-coloured pixels are mostly
     hair-coloured (G/R >= 0.875 or Lab hue >= 72 deg) is hair, shade tones included. Blonde hair in shade (185,151,118) is
     the same colour as pale skin in shade, so colour alone cannot split them; the inked strand outlines can.
  2. strict colour seeds for un-inked wisps: hair-coloured AND B/G <= 0.855 (skin highlights reach G/R 0.89 and hue 73-79
     but keep B/G ~0.87; blonde hair is B/G 0.78-0.85), closed 3x3, components >= 150 px.
  3. inside the freckles maps' nodot_nontan 'tuft' box: hue >= 70 or G/R >= 0.85 (tuft edges #C4A886 are G/R 0.857; the pale
     band around the tuft is 0.78-0.83 and stays skin).
  Tested on the v14 inputs (r2/test_skinmask.py): back hair block x700-960 y200-800 -> 0.4 % skin (probe.classes: 95 %);
  pale bands, tan thighs, MED shoulders, lower back, front midriff and chest -> 99-100 % skin.
- ink: luminance < 70 (anti-aliased edge pixels stay in the mask: the retone fit keeps their darkening as residual).
- own colour: the freckles maps' nodot 'areola' and 'navel' polygons and the nodot_nontan 'bandaid' box (all views that have
  them; the skin inside these boxes is TAN with no line, so excluding it changes nothing), plus the K5 balls once drawn (pass
  extra=bool mask). The tuft is excluded through the hair mask, not as a box.
Always pass e_target: inside the head polygon every TAN-target pixel is dropped (face, lips, the face lock, missed hair).
"""
import sys
import json
import numpy as np
import cv2
from PIL import Image

MAPS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/maps'


def _polys(view, keys_nodot=(), keys_nontan=()):
    try:
        j = json.load(open(f'{MAPS}/{view}.json'))
    except Exception:
        return []
    out = []
    for k in keys_nodot:
        p = j.get('nodot', {}).get(k)
        if p:
            out += [p] if isinstance(p[0][0], (int, float)) else p
    for k in keys_nontan:
        p = j.get('nodot_nontan', {}).get(k)
        if p:
            out += [p] if isinstance(p[0][0], (int, float)) else p
    return out


def _fill(shape, polys):
    m = np.zeros(shape, np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.round(np.asarray(p, float)).astype(np.int32)], 1)
    return m.astype(bool)


def _hue_gr(a):
    lab = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(float)
    hue = np.degrees(np.arctan2(lab[..., 2] - 128, lab[..., 1] - 128))
    gr = a[..., 1] / np.maximum(a[..., 0], 1)
    return hue, gr


def _skin_colour(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 150) & (r > g) & (g > b) & (r - b > 40)


def hair_mask15(img, view):
    a = np.asarray(img, float)[..., :3]
    H, W = a.shape[:2]
    sk = _skin_colour(a)
    hue, gr = _hue_gr(a)
    bg = a[..., 2] / np.maximum(a[..., 1], 1)
    lum = a @ np.array([0.299, 0.587, 0.114])
    hairish = sk & ((gr >= 0.875) | (hue >= 72))
    # 1. region vote: the art's ink lines (and the dark brown strand lines) cut the image into regions; a region whose
    #    skin-coloured pixels are mostly hair-coloured is hair, all of it (its shade tones included: blonde hair in shade,
    #    (185,151,118), is the same colour as pale skin in shade, so colour alone cannot split them)
    ink = cv2.dilate((lum < 110).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    n, lab = cv2.connectedComponents((~ink).astype(np.uint8), connectivity=4)
    tot = np.bincount(lab.ravel(), weights=sk.ravel(), minlength=n)
    hc = np.bincount(lab.ravel(), weights=hairish.ravel(), minlength=n)
    vote = (hc >= 0.5 * np.maximum(tot, 1)) & (tot >= 20)
    vote[0] = False
    m = vote[lab] & sk
    # 2. strict colour seeds outside inked regions (wisps over skin): hair-coloured and not a skin highlight
    #    (skin highlights reach G/R 0.89 and hue 73-79 but keep B/G ~0.87; blonde hair is B/G 0.78-0.85)
    seed = hairish & (bg <= 0.855)
    sm = cv2.morphologyEx(seed.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(sm)
    keep = np.zeros(n2, bool)
    keep[1:] = st2[1:, cv2.CC_STAT_AREA] >= 150
    m |= keep[lab2] & sk
    # 3. the tuft box (no ink around the wisps): stricter, so the pale band around the tuft stays skin
    tp = _fill((H, W), _polys(view, (), ('tuft',)))
    m |= tp & sk & ((hue >= 70) | (gr >= 0.85))
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    return m


def skin_mask15(img, view, extra=None, e_target=None):
    """Pass e_target (the base-tone map given to retone15): inside the view's head polygon, pixels whose target is TAN are
    dropped, so the face, lips, the face lock and any hair the colour tests miss can never be rebuilt (retone15 rebuilds a
    TAN-target pixel whose fit reads pale). Shoulder skin that the head polygon overlaps (herleft/herright y 455-486) has a
    MED target and stays in."""
    a = np.asarray(img, float)[..., :3]
    H, W = a.shape[:2]
    sk = _skin_colour(a)
    hue, gr = _hue_gr(a)
    sk &= (gr >= 0.52) & (gr <= 0.875)
    lum = a @ np.array([0.299, 0.587, 0.114])
    sk &= lum >= 70
    sk &= ~hair_mask15(a, view)
    own = _fill((H, W), _polys(view, ('areola', 'navel'), ('bandaid',)))
    sk &= ~own
    if extra is not None:
        sk &= ~np.asarray(extra, bool)
    if e_target is not None:
        head = _fill((H, W), _polys(view, ('head',)))
        sk &= ~(head & (np.broadcast_to(np.asarray(e_target, float), (H, W)) >= 0.999))
    return sk


def _load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)


if __name__ == '__main__':
    if sys.argv[1] == '--k4':
        inp, outp, view = sys.argv[2], sys.argv[3], sys.argv[4]
        a, b = _load(inp), _load(outp)
        hm = hair_mask15(a, view)
        d = np.abs(a - b).max(2)[hm]
        bad = int((d > 1).sum())
        print(f'K4 hair check {view}: hair px {int(hm.sum())}, changed > 1: {bad}, max change {int(d.max()) if d.size else 0}')
        sys.exit(1 if bad else 0)
    p, view = sys.argv[1], sys.argv[2]
    a = _load(p)
    hm = hair_mask15(a, view)
    sk = skin_mask15(a, view)
    print(f'{p.split("/")[-1]} ({view}): skin {sk.mean():.3f} of image, hair {hm.mean():.3f}')
    if len(sys.argv) > 3:
        Image.fromarray((sk * 255).astype(np.uint8)).save(sys.argv[3] + '_skin.png')
        Image.fromarray((hm * 255).astype(np.uint8)).save(sys.argv[3] + '_hair.png')
