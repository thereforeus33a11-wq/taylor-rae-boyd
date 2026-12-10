"""Clean master G3, local prep: the pod inputs, made exactly as trial G's prep_G.py makes them (Lanczos 2x of the
window as the model input; the original's own line art at the work scale (4x), prep_G.lineart, a filter of its
pixels; the original 1x as the style reference).
  python3 prep_master.py --src final_E2_MB.png [--variant E1_MA=final_E1_MA.png ...] [--geom geom.json] --out <work dir>
Windows:
  fig          the whole figure: bounding box of every non-background pixel + 24 px (G2's settings; G's 24 px pad)
  head_<name>  window_G3's REGION (core + 16 px feather + 24 px context) on the main source and on each variant
Line art for the whole figure is computed in horizontal strips with a 16 px (2x) overlap, which is identical to one
pass (every filter's reach is under 8 px at 2x). Writes <out>/in/*, jobs.json, windows.json."""
import argparse, json, os, shutil, sys, numpy as np, cv2
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import items_G3                                     # puts trial C / D / G / G3 code on the path
from prep_G import lineart
from c_outline import full_masks
from geom_G3 import Geom
CL = items_G3.CL
G2_SET = dict(denoise=0.40, line=1.0, tile=0.8, ipa=0.6)    # trial G, option G2
G3B_SET = dict(denoise=0.55, line=1.0, tile=0.6, ipa=0.6)   # trial G3, option G3b (face/head window)
PAD = 24


def fig_window(fin):
    bg, _ = full_masks(fin.astype(np.float32))
    ys, xs = np.nonzero(~bg); H, W = bg.shape
    return (max(int(xs.min()) - PAD, 0), max(int(ys.min()) - PAD, 0), min(int(xs.max()) + 1 + PAD, W), min(int(ys.max()) + 1 + PAD, H))


def lineart_strips(O2, rows=512, pad=16):
    h2 = O2.shape[0]; out = np.zeros((2 * h2, 2 * O2.shape[1]), np.uint8)
    for r0 in range(0, h2, rows):
        r1 = min(r0 + rows, h2); a, b = max(r0 - pad, 0), min(r1 + pad, h2)
        W4 = cv2.resize(O2[a:b], (2 * O2.shape[1], 2 * (b - a)), interpolation=cv2.INTER_LANCZOS4)
        la = lineart(W4)
        out[2 * r0:2 * r1] = la[2 * (r0 - a):2 * (r0 - a) + 2 * (r1 - r0)]
    return out


def write_window(fin, box, key, IN, strips=False):
    x0, y0, x1, y1 = box
    win = fin[y0:y1, x0:x1]; h, w = win.shape[:2]
    O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    la = lineart_strips(O2) if strips else lineart(cv2.resize(O2, (4 * w, 4 * h), interpolation=cv2.INTER_LANCZOS4))
    cv2.imwrite(f'{IN}/in2x_{key}.png', O2[:, :, ::-1])
    cv2.imwrite(f'{IN}/line4x_{key}.png', la)
    cv2.imwrite(f'{IN}/ref_{key}.png', win[:, :, ::-1])
    return dict(window_1x=list(box), in2x=[2 * w, 2 * h], work4x=[4 * w, 4 * h])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=items_G3.SRC_DEFAULT)
    ap.add_argument('--variant', action='append', default=[], help='name=path of a variant final (differs only in the eye/mouth boxes)')
    ap.add_argument('--main-name', default='E2_MB')
    ap.add_argument('--geom', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--skip-main-head', action='store_true', help='do not queue a head redraw of the main source')
    a = ap.parse_args()
    geo = Geom.load(a.geom)
    IN = f'{a.out}/in'; os.makedirs(IN, exist_ok=True)
    fin = cv2.imread(a.src)[:, :, ::-1]
    assert (fin.shape[1], fin.shape[0]) == geo.canvas, ('source size does not match the geometry canvas', fin.shape, geo.canvas)
    prompts = json.load(open(CL + '/trial_G/code/prompts.json'))
    shutil.copyfile(CL + '/trial_G/code/prompts.json', f'{IN}/prompts.json')
    shutil.copyfile(CL + '/trial_G3/code/workflow_G3_api.json', f'{IN}/workflow_G3_api.json')
    info = dict(src=a.src, geom=geo.cfg, windows={})
    # whole figure (G2)
    fw = fig_window(fin)
    info['windows']['fig'] = write_window(fin, fw, 'fig', IN, strips=True)
    bg, core = full_masks(fin.astype(np.float32))
    need = ndi.binary_dilation(~bg & ~core, iterations=8)[fw[1]:fw[3], fw[0]:fw[2]]
    cv2.imwrite(f'{IN}/need_fig.png', need.astype(np.uint8) * 255)
    regs = [[b[0] - fw[0], b[1] - fw[1], b[2] - fw[0], b[3] - fw[1], t] for b, t in geo.tag_regions(prompts)]
    json.dump(regs, open(f'{IN}/tags_fig.json', 'w'), indent=1)
    jobs = []
    # head window (G3b) on the main source and each variant
    heads = ([] if a.skip_main_head else [(a.main_name, a.src)]) + [tuple(v.split('=', 1)) for v in a.variant]
    for name, path in heads:
        f = cv2.imread(path)[:, :, ::-1]
        assert f.shape == fin.shape
        info['windows'][f'head_{name}'] = write_window(f, geo.region(), f'head_{name}', IN)
        jobs.append(dict(key=f'head_{name}', settings=G3B_SET, prompt='c1_face', ref='whole', need=None))
    jobs.append(dict(key='fig', settings=G2_SET, prompt='regions', ref='tile', need='need_fig.png'))
    json.dump(jobs, open(f'{IN}/jobs.json', 'w'), indent=1)
    info['head_region_1x'] = geo.region(); info['core_1x'] = geo.core(); info['variant_boxes'] = geo.variant_boxes()
    json.dump(info, open(f'{a.out}/windows.json', 'w'), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == '__main__':
    main()
