"""Scale every view so crown-to-sole equals the front's, and put the soles on the front's sole row."""
import sys, json, os, shutil
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from measure2 import figure

VH = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
OUT = VH + '/turnaround/final'
SETS = {
    'clothed': [('front', VH + '/him/him_front_Apose.png'),
                ('hisleft', VH + '/turnaround/clothed_hisleft/FINAL.png'),
                ('back', VH + '/turnaround/clothed_back/FINAL.png'),
                ('hisright', VH + '/turnaround/clothed_hisright/FINAL.png')],
    'nude': [('front', VH + '/turnaround/nude_front/FINAL.png'),
             ('hisleft', VH + '/turnaround/nude_hisleft/FINAL.png'),
             ('back', VH + '/turnaround/nude_back/FINAL.png'),
             ('hisright', VH + '/turnaround/nude_hisright/FINAL.png')],
}
PAD = 96

def align(src, s, cx, sole, W, H, target_sole):
    im = Image.open(src).convert('RGB')
    a = np.pad(np.asarray(im), ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge')
    big = Image.fromarray(a)
    nw, nh = round(big.width * s), round(big.height * s)
    sc = big.resize((nw, nh), Image.LANCZOS)
    # point (cx, sole) in source -> (cx+PAD, sole+PAD) in padded -> *s in scaled
    px, py = (cx + PAD) * s, (sole + PAD) * s
    left, top = round(px - cx), round(py - target_sole)
    return sc.crop((left, top, left + W, top + H))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    report = {}
    for set_name, views in SETS.items():
        present = [(v, p) for v, p in views if os.path.exists(p)]
        missing = [v for v, p in views if not os.path.exists(p)]
        report[set_name] = {'missing': missing, 'views': {}}
        if not present or present[0][0] != 'front':
            continue
        _, _, _, fy0, fy1, fx0, fx1 = figure(present[0][1])
        W, H = Image.open(present[0][1]).size
        FH = fy1 - fy0
        for v, p in present:
            _, _, _, y0, y1, x0, x1 = figure(p)
            s = FH / (y1 - y0)
            cx = (x0 + x1) / 2
            dst = f'{OUT}/{set_name}_{v}.png'
            if v == 'front':
                Image.open(p).convert('RGB').save(dst)  # canon front: unchanged pixels
            else:
                align(p, s, cx, y1, W, H, fy1).save(dst)
            _, _, _, ay0, ay1, ax0, ax1 = figure(dst)
            report[set_name]['views'][v] = {'src': p.replace(VH + '/', ''), 'src_crown': y0, 'src_sole': y1,
                                            'src_height': y1 - y0, 'scale': round(s, 5),
                                            'out_crown': ay0, 'out_sole': ay1, 'out_height': ay1 - ay0,
                                            'out_x': [ax0, ax1]}
    json.dump(report, open(VH + '/turnaround/_sheet_work/align_report.json', 'w'), indent=1)
    print(json.dumps(report, indent=1))
