"""Head-and-neck close-up strip: Current, A, B, C, D at one fixed crop (front view).

The crop stops at y 570, above the chest box (y 600+) and far above the
protected fly box (y 1000+), so only the head, hair, choker and neck show.
"""
from PIL import Image, ImageDraw, ImageFont

SP = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
BASE = SP + "/adult_cues"
SRC = [
    ("Current (with new chest)", SP + "/chest_swell/final/clothed_front.png"),
    ("A: body and neck cues", BASE + "/merged/A/front.png"),
    ("B: A + smaller head", BASE + "/merged/B/front.png"),
    ("C: B + small face changes", BASE + "/merged/C/front.png"),
    ("D: C pushed further", BASE + "/merged/D/front.png"),
]
BOX = (586, 50, 1106, 570)  # x0, y0, x1, y1 -- same window for all five
assert BOX[3] < 600, "crop must stay above the chest/torso"
OUT = BASE + "/drive/faces_closeup.jpg"

TILE = 448
GAP = 24
PAD = 30
LABEL_H = 64
GREY = (128, 128, 128)
BG = (238, 238, 238)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)

W = PAD * 2 + TILE * 5 + GAP * 4
H = PAD + LABEL_H + TILE + 50 + PAD
sheet = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sheet)
for i, (label, path) in enumerate(SRC):
    im = Image.open(path).convert("RGB")
    assert im.size == (1664, 2496), (path, im.size)
    tile = im.crop(BOX).resize((TILE, TILE), Image.LANCZOS)
    x = PAD + i * (TILE + GAP)
    tw = d.textlength(label, font=font)
    d.text((x + (TILE - tw) / 2, PAD + 14), label, fill=(30, 30, 30), font=font)
    sheet.paste(tile, (x, PAD + LABEL_H))
note = "Front view, head and neck only, same crop window for all five (x 586-1106, y 50-570 of the 1664 x 2496 image)."
d.text((PAD, PAD + LABEL_H + TILE + 14), note, fill=(70, 70, 70), font=small)
sheet.save(OUT, "JPEG", quality=88)
print(OUT, sheet.size)
