"""Three-quarter guides: proxy render at yaw 45 / 315 with every anchor projected. Guide only, NOT CANON."""
from overlays import *
tiles = []
for vk, th in (('yaw45', 45), ('yaw315', 315)):
    rgb = Image.fromarray(shade(DM[vk]))
    for name, box, s in ((vk + ' head', (int(U0(th)) - 260, 230, int(U0(th)) + 260, 600), 1.0),
                         (vk + ' body', (int(U0(th)) - 560, 100, int(U0(th)) + 560, 2460), 0.25)):
        im = rgb.crop(box).resize((int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)), Image.LANCZOS)
        draw_marks(im, vk, s, x0=box[0], y0=box[1], labels=(s >= 1), show_frontlift=False)
        tiles.append((name, im))
Hh = max(t.height for _, t in tiles) + 34
Ww = sum(t.width for _, t in tiles) + 6 * (len(tiles) + 1)
S2 = Image.new('RGB', (Ww, Hh), 'white'); d = ImageDraw.Draw(S2); x = 6
d.text((6, 2), 'NOT CANON - guide only: where each anchor lands at a new camera angle (proxy render; no drawing exists at these angles). hollow = proxy says hidden', fill=(200, 0, 0))
for n, t in tiles:
    S2.paste(t, (x, 30)); d.text((x, 18), n, fill=(0, 0, 0)); x += t.width + 6
S2.save(OV + 'threequarter_anchor_guides.png'); print(S2.size)
