#!/usr/bin/env python3
"""masks.py: protected regions the outline job must not change (other jobs own them).

  python3 masks.py            # (re)build tools/masks/*.png and masks.json, plus overlays

front  (clothed + bare): the face job's area  fix16/front/measure/allowed_mask.png  dilated 2 px
                         + the chest job's area fix16/chest/measure/allowed_mask.png dilated 2 px
                           (fix16/chest/mask_v16chest.png is used instead when it exists).
                           Chest box measured from that mask: x 639..961, y 505..676 (top of bust ... 12 px below the
                           underbust fold). The torso contour ink beside the bust is OUTSIDE the chest job's mask
                           (it keeps contour ink + 2 px clear), so the outline job owns that contour; the stricter
                           full rectangle is written as front_chest_box.png for anyone who wants it.
herleft, herright (clothed + bare): the profile head (face and head above the neck, rebuilt in v15): rows y <= 452
                           (measured: chin/jaw bottom ~ y 430-445 on both, the neck and shoulders start below 452).
back: nothing protected (the back head and hair are in scope).
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FIX16, KINDS, MASK_DIR, VIEWS, base_path, load_mask, load_rgb, save_json, save_mask, to_u8

FACE = os.path.join(FIX16, "front", "measure", "allowed_mask.png")
CHEST_FINAL = os.path.join(FIX16, "chest", "mask_v16chest.png")
CHEST = os.path.join(FIX16, "chest", "measure", "allowed_mask.png")
PROFILE_HEAD_MAX_Y = 452
CHEST_BOX = (639, 505, 961, 676)


def protect_mask_path(view, kind):
    p = os.path.join(MASK_DIR, f"protect_{view}_{kind}.png")
    if not os.path.exists(p):
        build()
    return p if os.path.exists(p) else None


def build(verbose=False):
    os.makedirs(MASK_DIR, exist_ok=True)
    info = {}
    for view in VIEWS:
        for kind in KINDS:
            img = load_rgb(base_path(view, kind))
            H, W, _ = img.shape
            m = np.zeros((H, W), bool)
            parts = []
            if view == "front":
                face = load_mask(FACE)
                m |= ndi.binary_dilation(face, iterations=2)
                parts.append(f"face {FACE} (+2 px)")
                chest_src = CHEST_FINAL if os.path.exists(CHEST_FINAL) else CHEST
                chest = load_mask(chest_src)
                m |= ndi.binary_dilation(chest, iterations=2)
                parts.append(f"chest {chest_src} (+2 px)")
                box = np.zeros((H, W), bool)
                x0, y0, x1, y1 = CHEST_BOX
                box[y0:y1 + 1, x0:x1 + 1] = True
                save_mask(os.path.join(MASK_DIR, "front_chest_box.png"), box)
            elif view in ("herleft", "herright"):
                m[:PROFILE_HEAD_MAX_Y + 1] = True
                parts.append(f"profile head rows y <= {PROFILE_HEAD_MAX_Y}")
            p = os.path.join(MASK_DIR, f"protect_{view}_{kind}.png")
            save_mask(p, m)
            info[f"{view}_{kind}"] = dict(path=p, pixels=int(m.sum()), parts=parts)
            # overlay
            ov = img.copy()
            ov[m] = ov[m] * 0.45 + np.array([255, 0, 255]) * 0.55
            Image.fromarray(to_u8(ov)).resize((W // 3, H // 3), Image.LANCZOS).save(os.path.join(MASK_DIR, f"overlay_{view}_{kind}.png"))
    info["chest_box"] = dict(xyxy=CHEST_BOX, note="bbox of the chest job's allowed mask; rule there: y >= collar+5 (505), y <= 676")
    save_json(os.path.join(MASK_DIR, "masks.json"), info)
    if verbose:
        for k, v in info.items():
            print(k, v)
    return info


if __name__ == "__main__":
    build(verbose=True)
