import sys, json
from PIL import Image, ImageDraw, ImageFont
import numpy as np

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D = T + '/../drive_pkg/upload/02'
R = T + '/fix16/defs/front/review_r0_anatomy'
P = {
    'v14b': T + '/fix14/front/bare_v14.png',
    'v14c': T + '/fix14/front/clothed_v14.png',
    'newb': T + '/fix16/defs/front/bare_v16defs.png',
    'newc': T + '/fix16/defs/front/clothed_v16defs.png',
    'v14ab': D + '/v14a/front_bare_v14a.png',
    'v14ac': D + '/v14a/front_clothed_v14a.png',
    'v13b': D + '/v13/front_bare_v13.png',
    'v13c': D + '/v13/front_clothed_v13.png',
    'v12b': D + '/v12/bare_front_bare.png',
    'v12c': D + '/v12/front_v12.png',
    'v07': D + '/v07/front_v7.png',
    'v11': D + '/v11/front_v11.png',
    'af7a': '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/af7a4a11-image.png',
}
_cache = {}


def img(k):
    if k not in _cache:
        _cache[k] = Image.open(P[k]).convert('RGB')
    return _cache[k]


def crop(k, box, s, resample=Image.NEAREST):
    im = img(k).crop(box)
    return im.resize((int(im.width * s), int(im.height * s)), resample)


def sheet(items, out, cols=None, label_h=22):
    # items: list of (label, PIL image)
    cols = cols or len(items)
    rows = (len(items) + cols - 1) // cols
    w = max(i.width for _, i in items)
    h = max(i.height for _, i in items)
    S = Image.new('RGB', (cols * (w + 6), rows * (h + label_h + 6)), (255, 255, 255))
    d = ImageDraw.Draw(S)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except Exception:
        f = None
    for n, (lab, im) in enumerate(items):
        r, c = divmod(n, cols)
        x, y = c * (w + 6), r * (h + label_h + 6)
        d.text((x + 3, y + 3), lab, fill=(0, 0, 0), font=f)
        S.paste(im, (x, y + label_h))
    S.save(out)
    print(out, S.size)


if __name__ == '__main__':
    pass
