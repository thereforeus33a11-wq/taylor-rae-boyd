#!/usr/bin/env python3
"""s1_warp.py - trim the crown dome (DECISIONS V point 1): vertical compression of the head above y Y1.
Identity for y >= Y1; the crown moves from CROWN_SRC to CROWN_DST; smoothstep ramp; rigid shift above the crown.
Background pixels of the result go back to v14's bytes where v14 is background too.
"""
import sys, os
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from f17lib import load_rgb, save_rgb, V14

F17 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
Y1, CROWN_SRC, CROWN_DST = 215.0, 70.0, 89.0


def ysrc_of(yd):
    D = CROWN_DST - CROWN_SRC
    t = np.clip((Y1 - yd) / (Y1 - CROWN_DST), 0, 1)
    s = t * t * (3 - 2 * t)
    return yd - D * s


def main(kind):
    img = load_rgb(os.path.join(F17, 'B/work/pal_%s_result.png' % kind))
    lab = np.asarray(Image.open(os.path.join(F17, 'maps/r1_%s_labels.png' % kind)))
    H, W = lab.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ys = ysrc_of(yy).astype(np.float32)
    out = np.stack([cv2.remap(img[..., k].astype(np.float32), xx, ys, cv2.INTER_LANCZOS4,
                              borderMode=cv2.BORDER_REPLICATE) for k in range(3)], -1)
    labw = cv2.remap(lab, xx, ys, cv2.INTER_NEAREST)
    out = np.where((yy >= Y1)[..., None], img, out)
    labw = np.where(yy >= Y1, lab, labw)
    v14 = load_rgb(V14[kind])
    lv = np.asarray(Image.open(os.path.join(F17, 'maps/v14_%s_labels.png' % kind)))
    bgm = (labw == 1) & (lv == 1)
    # keep a 2 px guard from the hair outline (its anti-aliased edge)
    nonbg = cv2.dilate((labw != 1).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    bgm &= ~nonbg
    out[bgm] = v14[bgm]
    save_rgb(os.path.join(F17, 'B/work/s1_%s.png' % kind), out)
    Image.fromarray(labw.astype(np.uint8)).save(os.path.join(F17, 'B/work/s1_%s_labels.png' % kind))
    print(kind, 'done; src y at 140,180,200:', ysrc_of(np.array([140., 180., 200.])))


if __name__ == '__main__':
    for k in sys.argv[1:] or ['clothed', 'bare']:
        main(k)
