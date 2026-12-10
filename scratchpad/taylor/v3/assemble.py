import numpy as np
from PIL import Image, ImageDraw, ImageFont
TARGET = np.array([204., 204., 204.]); GROUND = 2505
views = [("Front", "v3/FRONT_N21.png", 2504), ("Her left side", "v3/L4.png", 2505),
         ("Back", "v3/B2.png", 2492), ("Her right side", "v3/R5.png", 2510)]
OUT = "/home/user/kyoko-agent/taylor/v3"
names = {"Front": "front", "Her left side": "her_left_side", "Back": "back", "Her right side": "her_right_side"}
panels = []
for label, f, sole in views:
    im = np.array(Image.open(f).convert("RGB")).astype(np.float32)
    H, W = im.shape[:2]
    # fit a plane to the background (border bands, greyish pixels near the corner median)
    med = np.median(np.concatenate([im[:150, :150].reshape(-1, 3), im[-150:, -150:].reshape(-1, 3)]), 0)
    yy, xx = np.mgrid[0:H, 0:W]
    band = np.zeros((H, W), bool); band[:, :200] = True; band[:, -200:] = True; band[:120, :] = True
    sel = band & (np.abs(im - med).max(2) < 8)
    A = np.stack([np.ones(sel.sum()), xx[sel] / W, yy[sel] / H], 1)
    bgl = np.zeros_like(im)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, im[..., c][sel], rcond=None)
        bgl[..., c] = coef[0] + coef[1] * xx / W + coef[2] * yy / H
    d = np.abs(im - bgl).max(2)
    w = np.clip(1 - (d - 6) / 10, 0, 1)[..., None]
    im = im + (TARGET - bgl) * w
    # ground line
    dy = GROUND - sole
    if dy:
        sh = np.empty_like(im); sh[:] = TARGET
        if dy > 0: sh[dy:] = im[:-dy]
        else: sh[:dy] = im[-dy:]
        im = sh
    img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    img.save(f"{OUT}/{names[label]}.png")
    panels.append((label, img.crop((250, 0, 1446, H))))
pw, ph = panels[0][1].size
strip = 170
sheet = Image.new("RGB", (pw * 4, ph + strip), tuple(int(v) for v in TARGET))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 76)
d = ImageDraw.Draw(sheet)
for i, (label, p) in enumerate(panels):
    sheet.paste(p, (i * pw, 0))
    tw = d.textlength(label, font=font)
    d.text((i * pw + (pw - tw) / 2, ph + 40), label, fill=(70, 70, 70), font=font)
sheet.save(f"{OUT}/taylor_turnaround.png")
prev = sheet.resize((sheet.width * 1100 // sheet.height, 1100), Image.LANCZOS)
prev.save(f"{OUT}/taylor_turnaround_preview.jpg", quality=92)
print(sheet.size, prev.size)
