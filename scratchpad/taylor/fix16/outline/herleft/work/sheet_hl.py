"""sheet_hl.py: v14 vs v16outline at 2x for 12 regions -> herleft/sheet_herleft.png"""
from PIL import Image, ImageDraw
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
HL = SCR + "/fix16/outline/herleft"
R = [("1 belly front: wide whitish band -> thin blue-grey band", "bare", 600, 700, 680, 820),
     ("2 underbust crease joins outline", "bare", 650, 615, 725, 670),
     ("3 armpit front line: v14 gap y 500-535", "bare", 805, 458, 865, 618),
     ("4 waist gap V tip", "bare", 830, 840, 890, 900),
     ("5 groin crease (cut / offset)", "bare", 675, 1090, 735, 1180),
     ("6 forearm / buttock junction", "bare", 895, 955, 965, 1035),
     ("7 buttock curve", "clothed", 985, 1185, 1045, 1290),
     ("8 below shorts back hem", "clothed", 985, 1120, 1045, 1190),
     ("9 knee band-aid edge", "bare", 745, 1600, 805, 1700),
     ("10 far toe top (step)", "bare", 655, 2255, 725, 2300),
     ("11 heel: whitish strip, jagged edge", "clothed", 925, 2280, 995, 2365),
     ("12 far-ankle band at strap", "clothed", 720, 2288, 785, 2335)]
S = 2
img = {k: (Image.open(f"{SCR}/fix14/herleft/{k}_v14.png").convert("RGB"), Image.open(f"{HL}/{k}_v16outline.png").convert("RGB"))
       for k in ("bare", "clothed")}
tiles = []
for lab, k, x0, y0, x1, y1 in R:
    a, b = img[k]
    w, h = (x1 - x0) * S, (y1 - y0) * S
    t = Image.new("RGB", (2 * w + 6, h + 30), (255, 255, 255))
    t.paste(a.crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST), (0, 30))
    t.paste(b.crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST), (w + 6, 30))
    d = ImageDraw.Draw(t)
    d.text((2, 2), f"{lab}", fill=(180, 0, 0))
    d.text((2, 16), f"{k} ({x0},{y0})-({x1},{y1})   v14 | v16outline", fill=(60, 60, 60))
    tiles.append(t)
cols = 3; gap = 14
rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
W = max(sum(t.width for t in r) + gap * (len(r) - 1) for r in rows)
H = sum(max(t.height for t in r) for r in rows) + gap * (len(rows) - 1) + 30
out = Image.new("RGB", (W + 2 * gap, H + 2 * gap), (240, 240, 240))
d = ImageDraw.Draw(out)
d.text((gap, 8), "Taylor herleft - v14 (left of each pair) vs v16outline (right), 2x", fill=(0, 0, 0))
y = gap + 30
for r in rows:
    x = gap
    for t in r:
        out.paste(t, (x, y)); x += t.width + gap
    y += max(t.height for t in r) + gap
out.save(f"{HL}/sheet_herleft.png")
print(out.size)
