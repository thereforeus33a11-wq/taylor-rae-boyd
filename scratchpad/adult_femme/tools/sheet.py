"""Review images for an option, next to the base: 1x head-and-shoulders (y 40-660), 2x face, and full-body
thumbnails at 1/3 and 1/6. On the review copies everything from y 1000 down is flat grey (the fly is redone by
another job and is not part of this review). Writes options/<ID>/review_*.png."""
import sys, numpy as np
from PIL import Image, ImageDraw
import base as B
import canon as C

HEAD = {'front': (560, 40, 1120, 660), 'hisleft': (540, 40, 1100, 660)}
FACE = {'front': (690, 300, 1000, 530), 'hisleft': (620, 280, 840, 530)}


def grey_below(a, y=1000):
    a = a.copy(); a[y:] = (178, 175, 175); return a


def label(im, txt):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 8 * len(txt) + 8, 16], fill=(255, 255, 255)); d.text((4, 2), txt, fill=(0, 0, 0))
    return im


def pair(ims, labels):
    w = sum(i.width for i in ims) + 10 * (len(ims) - 1); h = max(i.height for i in ims)
    out = Image.new('RGB', (w, h), (255, 255, 255)); x = 0
    for i, t in zip(ims, labels):
        out.paste(label(i.copy(), t), (x, 0)); x += i.width + 10
    return out


def make(opt_id, opt_dir):
    for v in ('front', 'hisleft'):
        b = B.load_base(v); o = C.load(opt_dir + '/%s.png' % v)
        x0, y0, x1, y1 = HEAD[v]
        C.save_any(pair([Image.fromarray(b[y0:y1, x0:x1]), Image.fromarray(o[y0:y1, x0:x1])], ['base', opt_id]),
                   opt_dir + '/review_%s_head_1x.png' % v)
        x0, y0, x1, y1 = FACE[v]
        f = [Image.fromarray(z[y0:y1, x0:x1]).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS) for z in (b, o)]
        C.save_any(pair(f, ['base', opt_id]), opt_dir + '/review_%s_face_2x.png' % v)
        for k in (3, 6):
            t = [Image.fromarray(grey_below(z)).resize((C.W // k, C.H // k), Image.LANCZOS) for z in (b, o)]
            C.save_any(pair(t, ['base', opt_id]), opt_dir + '/review_%s_body_1-%d.png' % (v, k))


if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2])
