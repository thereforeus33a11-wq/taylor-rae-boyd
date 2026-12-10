"""Trial C (code only) on the five trial crops. Writes <crop>_2x.png, <crop>_1x.png and items.json."""
import sys, json, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from scipy import ndimage as ndi
from c_base import lum, clamped_up, thin_map, base2x_v2
from c_edges import rerender_edges
from c_ink import reink
from c_metal2 import apply_items2
from c_outline import full_masks, outline_composite

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
D = S + '/clean/trial_C'
PAD = 20
BOX = json.load(open(S + '/clean/crops/crops.json'))['boxes_x0y0x1y1']
# edge radius (2x px) from the audit's blur width per area; metal items in final 1x coordinates
NOSE = dict(name='nose hoop (H2)', kind='spline', neutral=True, trust=2.5,
            pts=[(924.5, 392.2), (927.4, 390.5), (929.9, 389.7), (932.0, 390.5), (934.1, 393.8), (935.3, 398.0),
                 (936.2, 402.2), (935.8, 405.5), (932.8, 403.8), (929.5, 402.2), (925.8, 400.0), (922.8, 397.6), (922.7, 395.0)])
LEAR = [dict(name='left-ear hoop (H4)', kind='ring', c=(1058.6, 421.0), rx=8.2, ry=20.0, ci=(1059.0, 421.0), rxi=3.0, ryi=13.5, trust=1.0, halo=2),
        dict(name='left-ear ball (H4)', kind='sphere', c=(1056.8, 398.0), rx=4.8, ry=4.8, trust=1.5, halo=2)]
REAR = dict(name='right-ear hoop (H3)', kind='ring', c=(853.0, 437.0), rx=8.7, ry=22.5, ci=(852.6, 436.0), rxi=3.2, ryi=15.0, ang=-6, trust=1.0, halo=2)
CFG = {
 'c1_face': dict(r=4, items=[dict(name='brow stud (H1)', kind='sphere', c=(1033.3, 284.6), rx=4.3, ry=5.9, trust=1.5), NOSE] + LEAR),
 'c2_ears_choker': dict(r=4, items=[NOSE, REAR] + LEAR + [
    dict(name='choker outer spike L (C2)', kind='tri', pts=[(880.0, 505.5), (898.5, 500.0), (897.5, 516.0)]),
    dict(name='choker inner spike L (C3)', kind='cone', tip=(903.6, 510.5), c=(916.6, 510.0), rx=6.5, ry=8.0),
    dict(name='choker stud (C4)', kind='sphere', c=(954.2, 510.5), rx=9.0, ry=9.0),
    dict(name='choker inner spike R (C3)', kind='cone', tip=(1011.9, 512.5), c=(995.6, 510.4), rx=6.5, ry=8.0),
    dict(name='choker outer spike R (C2)', kind='tri', pts=[(1040.0, 503.8), (1020.6, 500.0), (1021.9, 516.9)])]),
 'c3_hand_cuff': dict(r=5, items=[
    dict(name='cuff side spike L (A1)', kind='tri', pts=[(311.0, 1156.0), (340.0, 1163.0), (327.0, 1185.0)]),
    dict(name='cuff cone stud 1 (A1)', kind='cone', tip=(329.5, 1188.5), c=(348.0, 1182.0), rx=7.6, ry=7.6),
    dict(name='cuff dome (A1)', kind='sphere', c=(381.0, 1208.5), rx=12.3, ry=12.3),
    dict(name='cuff cone stud 2 (A1)', kind='cone', tip=(417.0, 1250.0), c=(414.5, 1233.5), rx=8.5, ry=8.0),
    dict(name='cuff side spike R (A1)', kind='tri', pts=[(430.0, 1235.0), (449.0, 1254.0), (425.0, 1250.0)])]),
 'c4_belt_navel_hem': dict(r=7, items=[
    dict(name='navel ring (T2)', kind='ring', c=(946.3, 1120.3), rx=27.1, ry=25.4, ci=(946.2, 1120.6), rxi=17.9, ryi=15.7, n_hl=2),
    dict(name='navel ring bead (T2)', kind='sphere', c=(945.7, 1098.8), rx=7.2, ry=7.2),
    dict(name='navel top ball (T2)', kind='sphere', c=(945.1, 1074.9), rx=8.0, ry=6.6),
    dict(name='buckle frame (B2)', kind='frame', outer=(903.0, 1180.5, 986.0, 1259.5), inner=(914.5, 1192.5, 974.5, 1247.5), rad=3.5, rad_in=1.5, n_hl=3, hl_min=10),
    dict(name='buckle prong (B2)', kind='bar', rect=(907.5, 1216.5, 937.5, 1224.5), rad=3.5, hl_min=10)]),
 'c5_boot_jeanshem': dict(r=5, items=[]),
}

def run(key, fin, bg_full, core_full, tag=''):
    x0, y0, x1, y1 = BOX[key]
    H1, W1 = fin.shape[:2]
    wx0, wy0, wx1, wy1 = max(x0 - PAD, 0), max(y0 - PAD, 0), min(x1 + PAD, W1), min(y1 + PAD, H1)
    win = fin[wy0:wy1, wx0:wx1]; h, w = win.shape[:2]
    cfg = CFG[key]
    t = time.time()
    ref = clamped_up(win, 2)
    base = base2x_v2(win, edge_gate=(45, 70, 6, 12), n_shock=0)
    thin = cv2.resize(thin_map(lum(win)).astype(np.float32), (w * 2, h * 2), interpolation=cv2.INTER_LINEAR)
    E, _ = rerender_edges(base, ref, 1 - thin, cfg['r'])
    bg1 = bg_full[wy0:wy1, wx0:wx1]; core1 = core_full[wy0:wy1, wx0:wx1]
    excl2 = cv2.resize((bg1 | core1).astype(np.uint8), (w * 2, h * 2), interpolation=cv2.INTER_NEAREST) > 0
    M, infos, mzone, malpha = apply_items2(E, ref, cfg['items'], wx0, wy0)
    allow = ~ndi.binary_dilation(mzone | ndi.binary_fill_holes(mzone), iterations=6) & ~excl2
    K = reink(M, ref, allow)
    O, am = outline_composite(K, win, bg1, core1, fig_extra2=malpha > 0.5)
    cx0, cy0 = (x0 - wx0) * 2, (y0 - wy0) * 2
    out2 = np.clip(O[cy0:cy0 + (y1 - y0) * 2, cx0:cx0 + (x1 - x0) * 2], 0, 255)
    out1 = cv2.resize(out2, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{D}/{key}{tag}_2x.png', np.round(out2).astype(np.uint8)[:, :, ::-1])
    cv2.imwrite(f'{D}/{key}{tag}_1x.png', np.round(out1).astype(np.uint8)[:, :, ::-1])
    # stage images for the look sheets (cut to the box)
    for nm, im in [('base', base), ('edges', E), ('metal', M), ('ink', K)]:
        cv2.imwrite(f'{D}/stages/{key}{tag}_{nm}_2x.png', np.clip(im[cy0:cy0 + (y1 - y0) * 2, cx0:cx0 + (x1 - x0) * 2], 0, 255).astype(np.uint8)[:, :, ::-1])
    dt = time.time() - t
    print(key + tag, f'{dt:.1f}s', [(i['name'], i.get('centre_1x')) for i in infos])
    return dict(seconds=round(dt, 2), items=infos)

if __name__ == '__main__':
    import os; os.makedirs(D + '/stages', exist_ok=True)
    allinfo = {}
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1].astype(np.float32)
    bg_full, core_full = full_masks(fin)
    keys = sys.argv[1:] or list(CFG)
    for k in keys:
        allinfo[k] = run(k, fin, bg_full, core_full)
    if not sys.argv[1:]:
        for v in ['E1_MA', 'E1_MB', 'E2_MA']:
            f = cv2.imread(S + f'/new_body/detail/mouth/final_{v}.png')[:, :, ::-1].astype(np.float32)
            allinfo['c1_face_' + v] = run('c1_face', f, bg_full, core_full, tag='_' + v)
        json.dump(allinfo, open(D + '/items.json', 'w'), indent=1)
