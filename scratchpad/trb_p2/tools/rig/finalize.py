"""Write the kept variants to face/aligned/ (pinned with pin.py), retouch where noted, write picks.json and the
contact sheet face/contact.png.  python3 finalize.py"""
import os, sys, json, shutil, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('TAYLOR_RIG_WORK') or sys.exit('set TAYLOR_RIG_WORK to the rig work folder (face/, body/, rig/)')
FACE = os.path.join(ROOT, 'face')
AL = os.path.join(FACE, 'aligned')

PICKS = {  # slot -> registered source (face/reg/), chosen after review of every try
    'x_smile': 'x_smile__t2', 'x_grin': 'x_grin__t3', 'x_laugh': 'x_laugh__t5', 'x_angry': 'x_angry__t1',
    'x_annoyed': 'x_annoyed__t2', 'x_sad': 'x_sad__t1', 'x_shy': 'x_shy__t1', 'x_smug': 'x_smug__t1',
    'x_surprised': 'x_surprised__t1', 'x_think': 'x_think__t1', 'x_worried': 'x_worried__t2', 'x_pout': 'x_pout__t1',
    'c_angry': 'c_angry__t1', 'c_annoyed': 'c_annoyed__t1', 'c_grin': 'c_grin__t2', 'c_pout': 'c_pout__t1',
    'c_sad': 'c_sad__t1', 'c_shy': 'c_shy__t1', 'c_smile': 'c_smile__t1', 'c_smug': 'c_smug__t1',
    'c_surprised': 'c_surprised__t1', 'c_think': 'c_think__t1', 'c_worried': 'c_worried__t1',
    'e_half': 'e_half__t1', 'e_wide': 'e_wide__t2', 'e_closed': 'e_closed__t1',
    'v_talk': 'v_talk__t1', 'v_A': 'v_A__t2', 'v_E': 'v_E__t3', 'v_F': 'v_F__t1', 'v_O': 'v_O__t2', 'v_U': 'v_U__t1',
}
NOTES = {
    'x_laugh': 'retouched: seedream drew pointed canines (fangs) in all 5 laugh tries; the two canine tips were trimmed by '
               'OpenCV inpainting (188 px at 1280 scale, boxes x574-594/y836-847 and x679-696/y825-834). Laugh is built '
               'from the grin (x_grin__t3) and its eyes are narrowed with the irises still showing.',
    'x_grin': 'teeth clenched; the canines read slightly pointed where they meet the lower teeth (mild, left as drawn).',
    'c_grin': 'closed-eye edit of x_grin__t3; same teeth note as x_grin.',
    'x_surprised': 'nose was drawn ~3.7 px (canon) higher; pinned back by pin.py.',
    'c_surprised': 'closed-eye edit of x_surprised__t1, nose pinned like x_surprised.',
    'e_wide': 'second try (first was too subtle).',
    'x_smug': 'the smirk is subtle (a half-lidded, slightly lopsided closed smile).',
}
FANG_BOXES = [(574, 594, 836, 847), (679, 696, 825, 834)]


def retouch_laugh(p):
    a = np.asarray(Image.open(p).convert('RGB')).copy(); Y = a.astype(float).mean(2)
    m = np.zeros(Y.shape, np.uint8)
    for x0, x1, y0, y1 in FANG_BOXES:
        m[y0:y1, x0:x1] = (Y[y0:y1, x0:x1] > 150)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    Image.fromarray(cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA)).save(p)
    return int(m.sum())


def contact(out):
    neutral = os.path.join(FACE, 'head1280.png')
    secs = [('expressions (eyes open)', ['neutral'] + [k for k in PICKS if k.startswith('x_')]),
            ('closed eyes, same expression', ['neutral'] + [k for k in PICKS if k.startswith('c_')]),
            ('eye states on neutral', ['neutral'] + [k for k in PICKS if k.startswith('e_')]),
            ('mouth shapes on neutral (lip-sync)', ['neutral'] + [k for k in PICKS if k.startswith('v_')])]
    cols, cell, lab, hdr = 7, 400, 30, 44
    box = (200, 260, 1080, 1140)  # whole face, brows to choker, both ears
    try:
        f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
        f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    except Exception:
        f1 = f2 = ImageFont.load_default()
    rows = sum((len(s) + cols - 1) // cols for _, s in secs)
    H = rows * (cell + lab) + len(secs) * hdr
    sh = Image.new('RGB', (cols * cell, H), (32, 32, 36)); d = ImageDraw.Draw(sh); y = 0
    for title, slots in secs:
        d.text((10, y + 8), title, fill=(255, 255, 255), font=f2); y += hdr
        for i, s in enumerate(slots):
            p = neutral if s == 'neutral' else os.path.join(AL, s + '.png')
            t = Image.open(p).convert('RGB').crop(box).resize((cell, cell), Image.LANCZOS)
            x = (i % cols) * cell; yy = y + (i // cols) * (cell + lab)
            sh.paste(t, (x, yy + lab))
            d.text((x + 8, yy + 3), s + (' *' if s in NOTES else ''), fill=(255, 230, 120) if s != 'neutral' else (140, 220, 255), font=f1)
            if s != 'neutral':
                d.rectangle([x, yy + lab, x + cell - 1, yy + lab + cell - 1], outline=(32, 32, 36), width=2)
        y += ((len(slots) + cols - 1) // cols) * (cell + lab)
    sh.save(out); return sh.size


if __name__ == '__main__':
    os.makedirs(AL, exist_ok=True)
    rp = os.path.join(AL, 'pin_report.json')
    if os.path.exists(rp): os.remove(rp)
    args = [f'{k}={os.path.join(FACE, "reg", v + ".png")}' for k, v in PICKS.items()]
    subprocess.run(['python3', os.path.join(HERE, 'pin.py')] + args, check=True, stdout=subprocess.DEVNULL)
    n = retouch_laugh(os.path.join(AL, 'x_laugh.png'))
    shutil.copy(os.path.join(FACE, 'head1280.png'), os.path.join(AL, 'neutral.png'))
    pins = json.load(open(rp))
    picks = {'neutral': 'neutral.png'}
    picks.update({k: k + '.png' for k in PICKS})
    meta = {'note': 'All files are 1280x1280 RGB at scale 2 of the canon head crop; canon_x = 525 + x/2, canon_y = 40 + y/2 '
                    '(see ../crop.json). neutral.png is the canon crop itself (no Venice call).',
            'scale': 2, 'origin_in_canon': [525, 40], 'model': 'seedream-v5-5-edit (2K, aspect 1:1) via vimg.py',
            'empty_slots': [], 'details': {}}
    for k, v in PICKS.items():
        meta['details'][k] = {'file': k + '.png', 'generated': f'gen/{v}.png', 'registered': f'reg/{v}.png',
                              'pin_px1280': pins[k]['applied_px1280'],
                              'nose_residual_px1280': pins[k]['after']['nose'][:2], 'note': NOTES.get(k, '')}
    json.dump({'slots': picks, **meta}, open(os.path.join(AL, 'picks.json'), 'w'), indent=1)
    print('laugh retouch px', n, 'contact', contact(os.path.join(FACE, 'contact.png')))
