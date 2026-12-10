"""Head-and-neck close-up strip: CTRL (current), E, F, G at the A-D close-up crop (front view).
Crop x 586-1106, y 50-570 stops above the chest box and far above y 1000. Shown 1:1 (no resample)."""
import os
from PIL import Image, ImageDraw, ImageFont
SP = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
AF = SP + "/adult_femme"
SRC = [
    ("Current (control)", SP + "/chest_swell/final/clothed_front.png"),
    ("E: face cues, light", AF + "/options/E/front.png"),
    ("F: E + head 90%, neck +6", AF + "/options/F/front.png"),
    ("G: F pushed, head 86%, neck +8", AF + "/options/G/front.png"),
]
BOX = (586, 50, 1106, 570)
assert BOX[3] < 600
OUT = AF + "/drive/faces_EFG.jpg"
assert os.path.realpath(OUT).startswith(os.path.realpath(AF) + "/")
TILE = BOX[2] - BOX[0]; GAP = 24; PAD = 30; LABEL_H = 64
BG = (238, 238, 238)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
W = PAD * 2 + TILE * 4 + GAP * 3
H = PAD + LABEL_H + TILE + 50 + PAD
assert W <= 2400, W
sheet = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(sheet)
for i, (label, path) in enumerate(SRC):
    im = Image.open(path).convert("RGB")
    assert im.size == (1664, 2496), (path, im.size)
    tile = im.crop(BOX)
    x = PAD + i * (TILE + GAP)
    tw = d.textlength(label, font=font)
    d.text((x + (TILE - tw) / 2, PAD + 14), label, fill=(30, 30, 30), font=font)
    sheet.paste(tile, (x, PAD + LABEL_H))
note = "Front view, head and neck only, same crop window for all four (x 586-1106, y 50-570 of the 1664 x 2496 image), shown at 1:1."
d.text((PAD, PAD + LABEL_H + TILE + 14), note, fill=(70, 70, 70), font=small)
sheet.save(OUT, "JPEG", quality=88)
print(OUT, sheet.size)
