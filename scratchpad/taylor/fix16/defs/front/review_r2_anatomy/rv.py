import sys, json
from PIL import Image, ImageDraw, ImageFont
import numpy as np
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
D = T + '/../drive_pkg/upload/02'
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
R = T + '/fix16/defs/front/review_r2_anatomy'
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
    'af7a': U + 'af7a4a11-image.png',
    'p1': U + '33a7fbe2-image.jpg',
    'p2': U + 'f0e82b9e-image.png',
    'p3': U + '9a2d88df-image.jpg',
    'o127': U + '12798f63-image.png',
    'o47': U + '47a9aab9-image.png',
    'o05': U + '05b4bed0-image.png',
    'tuft': T + '/fix16/defs/front/tuft_proposal/preview_defs_plus_tuft.png',
}
_cache = {}
def img(k):
    if k not in _cache:
        _cache[k] = Image.open(P[k]).convert('RGB')
    return _cache[k]
def crop(k, box, s, resample=Image.NEAREST):
    im = img(k).crop(box)
    return im.resize((int(round(im.width * s)), int(round(im.height * s))), resample)
def sheet(items, out, cols=None, label_h=22):
    cols = cols or len(items)
    rows = (len(items) + cols - 1) // cols
    w = max(i.width for _, i in items); h = max(i.height for _, i in items)
    S = Image.new('RGB', (cols * (w + 6), rows * (h + label_h + 6)), (255, 255, 255))
    d = ImageDraw.Draw(S)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except Exception: f = None
    for n, (lab, im) in enumerate(items):
        r, c = divmod(n, cols)
        x, y = c * (w + 6), r * (h + label_h + 6)
        d.text((x + 3, y + 3), lab, fill=(0, 0, 0), font=f)
        S.paste(im, (x, y + label_h))
    S.save(R + '/' + out); print(out, S.size)
def grid(im, box, s, step=10, col=(0,200,255)):
    # draw tick marks on border every step px of source coords
    d = ImageDraw.Draw(im)
    x0,y0,x1,y1 = box
    for x in range((x0//step+1)*step, x1, step):
        X=(x-x0)*s; L= 8 if x%50==0 else 4
        d.line([(X,0),(X,L)], fill=col); d.line([(X,im.height-L),(X,im.height)], fill=col)
    for y in range((y0//step+1)*step, y1, step):
        Y=(y-y0)*s; L= 8 if y%50==0 else 4
        d.line([(0,Y),(L,Y)], fill=col); d.line([(im.width-L,Y),(im.width,Y)], fill=col)
    return im
P['tuft2'] = T + '/fix16/defs/front/tuft_proposal/r2/bare_tuft_r2_composite.png'
P['mb'] = T + '/fix16/defs/front/work/r2/merge/bare_v16chest_defs_composite.png'
P['mc'] = T + '/fix16/defs/front/work/r2/merge/clothed_v16chest_defs_composite.png'
P['v11'] = D + '/v11/front_v11.png'
P['v10'] = D + '/v10/front_v10.png'
P['v08'] = D + '/v08/front_v8.png'
P['e0'] = U + 'e0ecdde0-image.png'
P['o58'] = U + '58a6821a-image.png'
P['o34'] = U + '34f934ad-image.png'
P['o6d'] = U + '6df88b20-image.png'
