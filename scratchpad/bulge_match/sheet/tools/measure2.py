from PIL import Image, ImageDraw
import numpy as np, sys, json
from scipy import ndimage

def raw_mask(a, thr):
    H, W, _ = a.shape
    side = np.concatenate([a[:, 25:140], a[:, W-140:W-25]], axis=1)
    bg = np.median(side, axis=1)
    k = 41
    pad = np.pad(bg, ((k//2, k//2), (0, 0)), mode='edge')
    bgs = np.stack([np.convolve(pad[:, c], np.ones(k)/k, mode='valid') for c in range(3)], axis=1)
    d = np.abs(a - bgs[:, None, :]).max(axis=2)
    return d, d > thr

def figure(path, thr=22):
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
    d, m = raw_mask(a, thr)
    m[:, :15] = False; m[:, -15:] = False; m[:5] = False; m[-5:] = False
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n+1))
    big = np.argmax(sizes) + 1
    fig = lab == big
    # also merge components that are large (>2000 px), e.g. a detached boot or hand
    for i, s in enumerate(sizes, 1):
        if s > 2000 and i != big:
            fig |= lab == i
    fig = ndimage.binary_fill_holes(fig)
    ys = np.where(fig.any(axis=1))[0]; xs = np.where(fig.any(axis=0))[0]
    return a, d, fig, int(ys[0]), int(ys[-1]), int(xs[0]), int(xs[-1])

if __name__ == '__main__':
    out = sys.argv[1]
    for p in sys.argv[2:]:
        a, d, fig, y0, y1, x0, x1 = figure(p)
        name = p.rstrip('/').split('/')[-2] if p.endswith('FINAL.png') else 'front'
        print(json.dumps({'view': name, 'crown': y0, 'sole': y1, 'h': y1-y0, 'x0': x0, 'x1': x1}))
        im = Image.fromarray(a.astype(np.uint8))
        # crop top and bottom with line
        cx = int(np.mean(np.where(fig[y0])[0]))
        top = im.crop((cx-200, max(0,y0-60), cx+200, y0+140)).copy()
        ImageDraw.Draw(top).line((0, y0-max(0,y0-60), 400, y0-max(0,y0-60)), fill=(255,0,0))
        bot = im.crop((x0-40 if x0>40 else 0, y1-200, min(im.width, x1+40), y1+40)).copy()
        ImageDraw.Draw(bot).line((0, 200, bot.width, 200), fill=(255,0,0))
        top.save(f'{out}/{name}_top.png'); bot.save(f'{out}/{name}_bot.png')
        Image.fromarray((fig*255).astype(np.uint8)).resize((416,624)).save(f'{out}/{name}_mask.png')
