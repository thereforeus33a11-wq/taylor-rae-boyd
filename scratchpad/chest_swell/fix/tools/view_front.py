import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
def tile(arr, box, sc, boost=None, lab=''):
    a = arr[box[1]:box[3], box[0]:box[2]].astype(float)
    if boost: a = np.clip(a * boost, 0, 255)
    im = Image.fromarray(a.astype(np.uint8)).resize((int((box[2] - box[0]) * sc), int((box[3] - box[1]) * sc)), Image.LANCZOS)
    t = Image.new('RGB', (im.width, im.height + 26), (250, 250, 248)); t.paste(im, (0, 26))
    ImageDraw.Draw(t).text((4, 3), lab, font=F, fill=(20, 20, 20)); return t
def row(tiles, out):
    W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
    o = Image.new('RGB', (W, max(t.height for t in tiles)), (250, 250, 248)); x = 0
    for t in tiles: o.paste(t, (x, 0)); x += t.width + 8
    o.save(out); print(out, o.size)
def load(p):
    return np.load(p) if p.endswith('.npy') else np.asarray(Image.open(p).convert('RGB'))
if __name__ == '__main__':
    items = [('flat', S + '/venice_help/turnaround/final/clothed_front.png'), ('s2', S + '/chest_swell/levels/s2/front.png'), ('new', S + '/chest_swell/fix/front_new.npy')]
    box = (650, 600, 1030, 860)
    row([tile(load(p), box, 1.2, None, n) for n, p in items], S + '/chest_swell/fix/look_front_1x.png')
    row([tile(load(p), box, 1.2, 4.0, n + ' (darks x4)') for n, p in items], S + '/chest_swell/fix/look_front_b4.png')
