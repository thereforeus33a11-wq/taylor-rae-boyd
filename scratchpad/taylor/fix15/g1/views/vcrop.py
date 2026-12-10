"""vcrop.py <key> x0 y0 x1 y1 out.png [zoom] [hlines y,y,..] [vlines x,x,..]
Read-only crop with coordinate ticks every 10 px (labels every 50) and optional marker lines.
keys: fb fc bb bc lb lc rb rc (v14 clean inputs) or a path."""
import sys
from PIL import Image, ImageDraw
B = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
V = {'f': 'front', 'b': 'back', 'l': 'herleft', 'r': 'herright'}
K = {'b': 'bare', 'c': 'clothed'}


def path(k):
    if len(k) == 2 and k[0] in V and k[1] in K:
        return f'{B}{V[k[0]]}/{K[k[1]]}_v14clean.png'
    return k


def crop(k, x0, y0, x1, y1, out, z=1.0, hl=(), vl=()):
    im = Image.open(path(k)).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.NEAREST if z >= 3 else Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for y in range((y0 // 10 + 1) * 10, y1, 10):
        Y = (y - y0) * z + z / 2
        L = 14 if y % 50 == 0 else 6
        d.line([(0, Y), (L, Y)], fill=(255, 0, 0), width=1)
        d.line([(im.width - L, Y), (im.width, Y)], fill=(255, 0, 0), width=1)
        if y % 50 == 0:
            d.text((16, Y - 5), str(y), fill=(255, 0, 0))
    for x in range((x0 // 10 + 1) * 10, x1, 10):
        X = (x - x0) * z + z / 2
        L = 14 if x % 50 == 0 else 6
        d.line([(X, 0), (X, L)], fill=(0, 0, 255), width=1)
        d.line([(X, im.height - L), (X, im.height)], fill=(0, 0, 255), width=1)
        if x % 50 == 0:
            d.text((X - 10, 16), str(x), fill=(0, 0, 255))
    for y in hl:
        Y = (y - y0) * z + z / 2
        d.line([(0, Y), (im.width, Y)], fill=(255, 0, 255), width=1)
        d.text((im.width - 40, Y - 11), str(y), fill=(255, 0, 255))
    for x in vl:
        X = (x - x0) * z + z / 2
        d.line([(X, 0), (X, im.height)], fill=(0, 160, 0), width=1)
    im.save(out)


if __name__ == '__main__':
    a = sys.argv
    k = a[1]
    x0, y0, x1, y1 = map(int, a[2:6])
    out = a[6]
    z = float(a[7]) if len(a) > 7 else 1
    hl = [int(v) for v in a[8].split(',')] if len(a) > 8 and a[8] not in ('-', '') else []
    vl = [int(v) for v in a[9].split(',')] if len(a) > 9 and a[9] not in ('-', '') else []
    crop(k, x0, y0, x1, y1, out, z, hl, vl)
