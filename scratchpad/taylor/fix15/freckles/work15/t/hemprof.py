import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F
from scipy import ndimage as ndi
bins = [0, 1, 2, 3, 4, 6, 9, 13, 20]
tot_e = np.zeros(len(bins) - 1); tot_o = np.zeros(len(bins) - 1)
for v in sys.argv[1:]:
    view = F.load_view(v)
    c = F.load_rgb('in2/%s_clothed.png' % v)[..., :3]; b = F.load_rgb('in2/%s_bare.png' % v)[..., :3]
    m = F.view_masks15(c, b, view)
    dd = F.density15(view, m)
    for k in range(int(__import__("os").environ.get("NSEED", "3"))):
        seed = int(view.get('seed', 15000)) + k
        D = F.sample_field(dd, m, seed)
        D0 = D.copy()
        D, _ = F.tidy15(D, dd, m, view, seed)
        for tag, DD in (('raw', D0), ('tidy', D)):
            res = F.apply_pair15(c, b, DD, m)
            H, W = m['zone'].shape
            occ = m['occ_clothed']
            docc, (iy, ix) = ndi.distance_transform_edt(~occ, return_indices=True)
            lab = dd['parts']['label']
            docc = np.where(lab == lab[iy, ix], docc, 1e6)
            vis = F.freckle_visible(m); z = m['zone']
            allowed = (z == F.Z_TAN) | (z == F.Z_TEE)
            vcf = m['vis_clothed'] & allowed & (F.edt(~vis) >= F.CAL['clear_px'] + 1.0)
            kc = res['kept_clothed']; Dc = DD[kc]; Dc = Dc[Dc[:, 9] == 0]
            dv = docc[np.clip(Dc[:, 1].astype(int), 0, H - 1), np.clip(Dc[:, 0].astype(int), 0, W - 1)]
            e = []; o = []
            for a0, a1 in zip(bins[:-1], bins[1:]):
                sel = vcf & (docc >= a0) & (docc < a1) if a0 > 0 else vcf & (docc < a1)
                e.append(dd['dens'][sel].sum() / 2500.0)
                o.append(((dv >= a0) & (dv < a1)).sum() if a0 > 0 else (dv < a1).sum())
            e = np.array(e); o = np.array(o, float)
            print(v, k, tag, ' '.join('%d-%d:%.0f/%.1f' % (a0, a1, oo, ee) for a0, a1, oo, ee in zip(bins[:-1], bins[1:], o, e)), flush=True)
            if tag == 'tidy':
                tot_e += e; tot_o += o
print('TOTAL ratio per bin', ' '.join('%d-%d:%.2f' % (a0, a1, oo / max(ee, 1e-6)) for a0, a1, oo, ee in zip(bins[:-1], bins[1:], tot_o, tot_e)))
