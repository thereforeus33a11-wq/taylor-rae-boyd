"""python3 -I apptest_sheets.py <shots dir> <preview dir>: contact sheets of the Playwright screenshots"""
import sys, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]


def sheet(names, fn, cols, w):
    ims = [Image.open(os.path.join(d, n + '.png')).convert('RGB') for n in names]
    h = int(ims[0].height * w / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * (h + 22)), (24, 24, 24))
    dr = ImageDraw.Draw(S)
    for i, (n, im) in enumerate(zip(names, ims)):
        x, y = (i % cols) * w, (i // cols) * (h + 22)
        S.paste(im.resize((w, h), Image.LANCZOS), (x, y + 22))
        dr.text((x + 6, y + 5), n, fill=(230, 230, 230))
    S.save(os.path.join(out, fn))
    print(fn, S.size)


live = ['live_bust_idle', 'live_bust_smile', 'live_bust_grin', 'live_bust_laugh', 'live_bust_angry', 'live_bust_surprised',
        'live_bust_shy', 'live_bust_talk_A', 'live_bust_talk_O', 'live_face', 'live_full', 'app_index_after_wake']
sheet(live, 'apptest_live.png', 6, 330)
sheet(sorted(f[:-4] for f in os.listdir(d) if f.startswith('exact_')), 'apptest_exact.png', 7, 300)
