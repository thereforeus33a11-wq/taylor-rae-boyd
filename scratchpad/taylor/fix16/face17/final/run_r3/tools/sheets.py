"""sheets.py - final comparison sheets in face17/final: head_1x, head_3x, eyes_4x, whole_1x (+ a small whole preview)."""
import os
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
OUT = T + '/fix16/face17/final'
SRC = {'v14': T + '/fix14/front/{k}_v14.png', 'v15face': T + '/fix15/front_face/{k}_v15face.png',
       'v17face': OUT + '/{k}_v17face.png'}
HEAD = (560, 0, 1042, 490)
# 7570699c iris centres (cyan blob centroids) and ours (straight.py), for an IOD-matched, eye-aligned original crop
OG_MID, OG_IOD = (794.4, 317.2), 140.4
MID, IOD = (799.5, 273.6), 108.0


def font(s):
    p = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    return ImageFont.truetype(p, s) if os.path.exists(p) else ImageFont.load_default()


def tile(name, k, box, sc):
    im = Image.open(SRC[name].format(k=k)).convert('RGB').crop(box)
    if sc != 1:
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST if sc > 1 else Image.LANCZOS)
    return im


def og_tile(box):
    s = IOD / OG_IOD
    w, h = box[2] - box[0], box[3] - box[1]
    im = Image.open(U + '/7570699c-image.png').convert('RGB')
    # output pixel (u, v) -> our (box0+u, box1+v) -> original
    a = 1 / s
    c = OG_MID[0] + (box[0] - MID[0]) / s
    f = OG_MID[1] + (box[1] - MID[1]) / s
    return im.transform((w, h), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BICUBIC, fillcolor=(255, 255, 255))


def sheet(rows, path, lab=24, gap=8):
    w = max(t.width for r in rows for _, t in r)
    h = max(t.height for r in rows for _, t in r)
    cols = max(len(r) for r in rows)
    S = Image.new('RGB', (cols * (w + gap) - gap, len(rows) * (h + lab + gap) - gap), 'white')
    d = ImageDraw.Draw(S)
    f = font(lab - 6)
    for j, r in enumerate(rows):
        for i, (name, im) in enumerate(r):
            x, y = i * (w + gap), j * (h + lab + gap)
            d.text((x + 3, y + 2), name, fill='black', font=f)
            S.paste(im, (x, y + lab))
    S.save(path, optimize=True)
    print(path, S.size, os.path.getsize(path) // 1024, 'KB')


def main():
    names = ('v14', 'v15face', 'v17face')
    rows = []
    for k in ('clothed', 'bare'):
        r = [('%s %s' % (n, k), tile(n, k, HEAD, 1)) for n in names]
        r.append(('original 7570699c (scaled to IOD)', og_tile(HEAD)))
        rows.append(r)
    sheet(rows, OUT + '/head_1x.png')
    box = (680, 190, 920, 450)
    sheet([[('%s %s 3x' % (n, k), tile(n, k, box, 3)) for n in names] for k in ('clothed', 'bare')],
          OUT + '/head_3x.png')
    box = (690, 215, 910, 300)
    sheet([[('%s %s 4x' % (n, k), tile(n, k, box, 4)) for k in ('clothed', 'bare')] for n in names],
          OUT + '/eyes_4x.png')
    full = (0, 0, 1696, 2528)
    sheet([[('%s %s 1x' % (n, k), tile(n, k, full, 1)) for k in ('clothed', 'bare') for n in ('v14', 'v17face')]],
          OUT + '/whole_1x.png', lab=40)
    sheet([[('%s %s' % (n, k), tile(n, k, full, 0.3)) for k in ('clothed', 'bare') for n in ('v14', 'v17face')]],
          OUT + '/run_r2/look/whole_small.png')


if __name__ == '__main__':
    main()
