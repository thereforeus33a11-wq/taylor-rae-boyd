"""Comparison sheets: canon | A | B, full body at 1/3 size, and head/neck crops at 1:1.
Writes options/sheet_<view>.png and options/sheet_<view>_head.png."""
import sys
from PIL import Image, ImageDraw
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C

HEAD = {'front': (560, 40, 1120, 620), 'hisleft': (540, 40, 1100, 620)}
GAP, LAB = 12, 34


def row(imgs, labels, out):
    w = sum(i.width for i in imgs) + GAP * (len(imgs) - 1); h = max(i.height for i in imgs) + LAB
    s = Image.new('RGB', (w, h), 'white'); d = ImageDraw.Draw(s); x = 0
    for im, lb in zip(imgs, labels):
        s.paste(im, (x, LAB)); d.text((x + 8, 10), lb, fill=(0, 0, 0)); x += im.width + GAP
    C.save_any(s, out)


if __name__ == '__main__':
    for v in ('front', 'hisleft'):
        ims = [Image.fromarray(C.load_canon(v))] + [Image.open(C.BASE + '/options/%s/%s.png' % (o, v)).convert('RGB') for o in 'AB']
        labels = ['canon', 'A: body + neck cues', 'B: A + head 0.88']
        row([i.resize((i.width // 3, i.height // 3), Image.LANCZOS) for i in ims], labels, C.BASE + '/options/sheet_%s.png' % v)
        row([i.crop(HEAD[v]) for i in ims], labels, C.BASE + '/options/sheet_%s_head.png' % v)
