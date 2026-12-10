"""herleft fix round 2 driver: build strokes, clip masks, render light + defs layers from the v14 bases, speck pass,
standard gate on the defs layer, light-layer checks, final composites and masks, bare/clothed identity check."""
import json, os, shutil, subprocess, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
TOOLS = T + '/fix16/defs/tools'
H = T + '/fix16/defs/herleft'
R2 = H + '/r2'
OUT = R2 + '/out'
KINDS = ('bare', 'clothed')
RIM_BOX = (938, 1284, 972, 1296)      # inclusive, review r1 D1
TUFT_BOX = (656, 1026, 700, 1152)     # inclusive, review r1 D2 (x660-694, y1030-1150) + 4 px for tips


def sh(cmd, log=None):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if log:
        with open(log, 'w') as f:
            f.write(r.stdout + r.stderr)
    if r.returncode not in (0,):
        print(r.stdout[-3000:], r.stderr[-3000:])
    return r


def box_mask(shape, b):
    m = np.zeros(shape, bool)
    m[b[1]:b[3] + 1, b[0]:b[2] + 1] = True
    return m


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(R2 + '/clip', exist_ok=True)
    bk = H + '/r1/finals_backup'
    if not os.path.isdir(bk):
        os.makedirs(bk)
        for k in KINDS:
            for suf in ('_defs_layer.png', '_defs_mask.png', '_v16defs.png', '_strokes.json'):
                shutil.copy2(f'{H}/{k}{suf}', f'{bk}/{k}{suf}')
        shutil.copy2(f'{H}/sheet_herleft.png', f'{bk}/sheet_herleft.png')
    r = sh(f'python3 {R2}/build_strokes_r2.py')
    print(r.stdout)
    base = {k: dl.load_rgb(f'{T}/fix14/herleft/{k}_v14.png') for k in KINDS}
    shp = base['bare'].shape[:2]
    # ---- light-layer clip masks
    fm_b = dl.figure_masks(base['bare'])
    dl.save_mask(R2 + '/clip/light_rim_box.png', box_mask(shp, RIM_BOX))
    tb = box_mask(shp, TUFT_BOX)
    dl.save_mask(R2 + '/clip/light_tuft_box.png', tb)
    dl.save_mask(R2 + '/clip/light_tuft_offskin.png', tb & ~fm_b['skin'])
    # ---- light layers
    for k in KINDS:
        sh(f'python3 {TOOLS}/defline.py --base {T}/fix14/herleft/{k}_v14.png --strokes {H}/{k}_light_strokes.json '
           f'--out {OUT}/r2_{k}_light --view herleft --kind {k} --quiet', log=f'{OUT}/r2_{k}_light_render.txt')
    lm = np.zeros(shp, bool)
    for k in KINDS:
        lm |= np.array(Image.open(f'{OUT}/r2_{k}_light_layer.png'))[..., 3] > 0
    dl.save_mask(R2 + '/clip/light_union.png', lm)
    # ---- clips, defs pass 1, specks, pass 2
    excl_path = R2 + '/clip/speck_exclude.png'
    dl.save_mask(excl_path, np.zeros(shp, bool))
    for p in (1, 2, 3):
        r = sh(f'python3 {R2}/tools/mkclip_r2.py {R2}/clip --light-mask {R2}/clip/light_union.png --exclude {excl_path}')
        print('clip', r.stdout.strip()[:400])
        specks = np.zeros(shp, bool)
        for k in KINDS:
            sh(f'python3 {TOOLS}/defline.py --base {T}/fix14/herleft/{k}_v14.png --strokes {H}/{k}_strokes.json '
               f'--out {OUT}/r2_{k}_defs --view herleft --kind {k} --quiet', log=f'{OUT}/r2_{k}_defs_render.txt')
            ch = np.array(Image.open(f'{OUT}/r2_{k}_defs_layer.png'))[..., 3] > 0
            lab, n = ndi.label(ch, structure=np.ones((3, 3)))
            sz = ndi.sum(np.ones(shp), lab, np.arange(1, n + 1)) if n else []
            small = [i + 1 for i, s in enumerate(sz) if s < 10]
            for i in small:
                ys, xs = np.nonzero(lab == i)
                print(f'  pass {p} {k}: speck {len(ys)} px at x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
                specks |= cv2.dilate((lab == i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        if not specks.any():
            print(f'  pass {p}: no specks')
            break
        dl.save_mask(excl_path, dl.load_mask(excl_path) | specks)
    # ---- gate the defs layer (standard gate) and finals
    summary = {}
    for k in KINDS:
        g = sh(f'python3 {TOOLS}/gate.py --base {T}/fix14/herleft/{k}_v14.png --prefix {OUT}/r2_{k}_defs --view herleft '
               f'--kind {k} --g-min-alpha 0.1 --core-check --out {OUT}/r2_{k}_gate', log=f'{OUT}/r2_{k}_gate.txt')
        last = [l for l in g.stdout.strip().splitlines() if l.strip()][-1] if g.stdout.strip() else 'NO OUTPUT'
        print(f'== {k} defs gate: {last}')
        dlayer = np.array(Image.open(f'{OUT}/r2_{k}_defs_layer.png'))
        llayer = np.array(Image.open(f'{OUT}/r2_{k}_light_layer.png'))
        dcomp = dl.load_rgb(f'{OUT}/r2_{k}_defs_composite.png')
        final = dl.composite_layer(dcomp, llayer)
        overlap = int(((dlayer[..., 3] > 0) & (llayer[..., 3] > 0)).sum())
        # one RGBA holding both (exact because they are disjoint): alpha_composite(v14, both) == final
        both = dlayer.copy()
        lon = llayer[..., 3] > 0
        both[lon] = llayer[lon]
        chk = dl.composite_layer(base[k], both)
        Image.fromarray(dlayer, 'RGBA').save(f'{H}/{k}_defs_layer.png')
        Image.fromarray(llayer, 'RGBA').save(f'{H}/{k}_defs_light_layer.png')
        Image.fromarray(both, 'RGBA').save(f'{H}/{k}_defs_layer_with_light.png')
        Image.fromarray(final).save(f'{H}/{k}_v16defs.png')
        dmask = dlayer[..., 3] > 0
        dl.save_mask(f'{H}/{k}_defs_mask.png', dmask | lon)
        dl.save_mask(f'{H}/{k}_defs_dark_mask.png', dmask)
        dl.save_mask(f'{H}/{k}_defs_light_mask.png', lon)
        diff = np.any(final != base[k], axis=-1)
        prot = np.zeros(shp, bool)
        for m in dl.protect_masks(base[k].shape, 'herleft').values():
            prot |= m
        allowed = box_mask(shp, RIM_BOX) | (box_mask(shp, TUFT_BOX) if k == 'bare' else np.zeros(shp, bool))
        Lb = dl.luma(base[k].astype(np.float32)); Lf = dl.luma(final.astype(np.float32))
        summary[k] = dict(
            defs_gate=last,
            L_A_outside_union_mask=int((diff & ~(dmask | lon)).sum()),
            L_B_protect_changed=int((diff & prot).sum()),
            L_C_chain_exact=int(np.any(chk != final, axis=-1).sum()),
            L_C_layers_overlap=overlap,
            L_D_light_outside_allowed_boxes=int((lon & ~allowed).sum()),
            L_E_light_px=int(lon.sum()),
            L_F_lightened_px_outside_light=int(((Lf - Lb) >= 2).sum() - ((Lf - Lb >= 2) & lon).sum()),
            dark_px=int(dmask.sum()), union_px=int((dmask | lon).sum()))
    # ---- light identical in both kinds on the rim band
    lb = np.array(Image.open(f'{OUT}/r2_bare_light_layer.png'))
    lc = np.array(Image.open(f'{OUT}/r2_clothed_light_layer.png'))
    rb = box_mask(shp, RIM_BOX)
    summary['rim_band_layer_identical'] = bool((lb[rb] == lc[rb]).all())
    summary['clothed_light_outside_rim'] = int(((lc[..., 3] > 0) & ~rb).sum())
    # ---- bare vs clothed composites on pixels where the v14 bases are identical
    same = np.all(base['bare'] == base['clothed'], axis=-1)
    fb = dl.load_rgb(f'{H}/bare_v16defs.png'); fc = dl.load_rgb(f'{H}/clothed_v16defs.png')
    tuft = box_mask(shp, TUFT_BOX)
    dif = np.any(fb != fc, axis=-1) & same
    summary['composites_differ_on_identical_base_px'] = int(dif.sum())
    summary['  of_which_in_tuft_box_bare_only'] = int((dif & tuft).sum())
    summary['composites_differ_on_identical_base_px_outside_tuft'] = int((dif & ~tuft).sum())
    with open(f'{OUT}/r2_summary.json', 'w') as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
