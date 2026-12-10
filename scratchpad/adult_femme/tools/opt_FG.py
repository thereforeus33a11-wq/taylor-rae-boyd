"""Options F and G: option E's adult-femme face (F: exactly E's face; G: one step further), then the head and hair
scaled as ONE piece (F 0.90, G 0.86) with the A-D head-scale code (background rebuilt behind the old head, strand
re-joined, neck plate under the smaller jaw), then the neck lifted (F +6 px, G +8 px) with D's harmonic lift.
Nothing masculine: no Adam's apple, tendons, jaw push or shoulder change. Pixel work only.
Every face edit is made on the full-size head; the one resample is the head scale. The bow line and the jaw
speck clean-up (E applied them on the sheet) are applied to the warped full-size head layer just before scaling."""
import sys, os, json, copy, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme/tools')
import base
import canon as C, facecues as FC, headscale as HS, headscale_cd as HSCD, opt_C, opt_D
import face_field, lift as LF, opt_E

PRM = {}
PRM['F'] = dict(opt_E.PRM, s=0.90, neck=6, lift=4,                       # lift: only for the full-size guard copy
                flush={'front': (0.80, 32, 48), 'hisleft': (0.65, 40, 56)})
PRM['G'] = dict(opt_E.PRM, s=0.86, neck=8, lift=6, k=0.90, lid=2.0,   # lid 3 notched the liner (see NOTES)
                corner=2.0, lower=2.0, spec_pull=0.6,
                darken=0.06, wing=5.0, prof_lid=3.0, keep_ell={'front': 0.55, 'hisleft': 0.66}, keep_rest=0.03,
                flush={'front': (0.90, 32, 48), 'hisleft': (0.75, 40, 56)}, contour=0.10, collar=0.6, collar_clip=(805, 541, 885, 583))


class PostWarp:
    """Wraps HS.scale_layer (entered BEFORE HeadWarpHook, so it runs on the warped full-size layer, right before
    the resample): fn(full_rgb_float, a) -> full_rgb_float, applied to the layer crop in full-image coordinates."""
    def __init__(self, fn, a, box=(540, 20)):
        self.fn, self.a, self.box = fn, a, box

    def __enter__(self):
        self._sl = HS.scale_layer; orig = self._sl
        def sl(rgb, alpha, s, anchor, out_box):
            bx, by = self.box; h, w = alpha.shape
            full = self.a.astype(np.float32).copy()
            full[by:by + h, bx:bx + w] = rgb
            full = self.fn(full)
            return orig(full[by:by + h, bx:bx + w], alpha, s, anchor, out_box)
        HS.scale_layer = sl
        return self

    def __exit__(self, *a):
        HS.scale_layer = self._sl


def nape_patch(out, a, can, s, anchor, rows=(484, 516), xr=(905, 952)):
    """Profile. In the base the back hair hangs over the choker's back end (that hair sits on the body plate, so
    the head-scale code leaves it behind and redraws a clean choker end). Here that hair, right of the choker-end
    line (x = 919.5 + 0.47 (y - 488), the hair's own outline), is scaled with the head about the same anchor and
    laid back over the choker, so the scaled hair outline continues down over the choker as in the base and no
    square choker corner shows above it."""
    y0, y1 = rows; x0, x1 = xr
    gy, gx = np.mgrid[0:C.H, 0:C.W].astype(np.float32)
    x_e = 919.5 + 0.47 * (gy - 488.0) - 1.0
    cov = np.clip(gx - x_e + 0.5, 0, 1)
    box = np.zeros((C.H, C.W), np.float32); box[y0:y1, x0:x1] = 1
    fig = C.feather(C.figmask(can, 18), 0.7)
    al = (cov * box * fig).astype(np.float32)
    bx0, by0, bx1, by1 = (540, 20, 1130, 600)
    rgb_s, al_s = HS.scale_layer(a[by0:by1, bx0:bx1].astype(np.float32), al[by0:by1, bx0:bx1], s,
                                 (anchor[0] - bx0, anchor[1] - by0), (0, 0, bx1 - bx0, by1 - by0))
    A = np.zeros((C.H, C.W), np.float32); A[by0:by1, bx0:bx1] = np.clip(al_s, 0, 1)
    R = np.zeros((C.H, C.W, 3), np.float32); R[by0:by1, bx0:bx1] = rgb_s
    o = out.astype(np.float32) * (1 - A[..., None]) + R * A[..., None]
    res = np.clip(np.rint(o), 0, 255).astype(np.uint8)
    return res, int((A > 0.02).sum())


class AlphaPre:
    """Wraps HS.scale_layer (entered AFTER HeadWarpHook, so it sees the head layer's alpha in base coordinates,
    before the face warp): alpha *= keep (a full-size map, base coordinates)."""
    def __init__(self, keep, box=(540, 20)):
        self.keep, self.box = keep, box

    def __enter__(self):
        self._sl = HS.scale_layer; orig = self._sl
        def sl(rgb, alpha, s, anchor, out_box):
            bx, by = self.box; h, w = alpha.shape
            return orig(rgb, alpha * self.keep[by:by + h, bx:bx + w], s, anchor, out_box)
        HS.scale_layer = sl
        return self

    def __exit__(self, *a):
        HS.scale_layer = self._sl


def front_layer_keep(can, log):
    """Front head layer: leave out (1) the top few px of the two neck outlines that the head-scale code's layer
    edge (4 px below the jaw band) takes with the head: scaled, they become short dark stubs just inside the neck
    under the smaller jaw; (2) the long strand's left outline below where the back hair stops touching it (the
    layer's 4 px margin takes it with the hair): scaled, it becomes a ghost line left of the re-joined strand.
    Both places then show what the head-scale code puts under the layer (neck plate / rebuilt background)."""
    L = C.lum(can).astype(np.float32)
    drop = np.zeros((C.H, C.W), np.float32)
    jbot, rows = HS.neck_column_front(can)
    n = 0
    # jaw-band bottom, extrapolated into the outline columns from the clean jaw columns next to them
    for cols_fit, cols_out in (((807, 816), (801, 808)), ((882, 890), (889, 897))):
        xs = np.arange(*cols_fit); k = np.polyfit(xs, [jbot[x] for x in xs], 1)
        for x in range(*cols_out):
            yb = np.polyval(k, x)
            for y in range(int(np.floor(yb)) + 1, int(yb) + 9):
                w = float(np.clip(y - (yb + 0.5), 0, 1))
                if L[y, x] < 120 and w > 0:
                    drop[y, x] = max(drop[y, x], w); n += 1
    ext = HS.strand_extents(can, (440, 545), 915, 975, 946)
    bgL = ~C.figmask(can, 18)
    m = 0
    for y in range(470, 545):
        l, r, c = ext[y]
        if bgL[y, l - 4:l - 1].all():                    # no hair left of the strand on this row
            drop[y, l - 1:r + 2] = 1.0; m += r - l + 3
    log['layer_drop_px'] = dict(neck_outline_tops=n, strand_rows_px=m)
    return 1.0 - drop


def neck_ghosts(out, dbg, box=(850, 430, 935, 492)):
    """Profile, on the neck behind the jaw: faint remnants of the hair tips that hung over the neck in the base
    (the head-scale code inpaints them, but a faint parallel line can stay next to the moved tip). Pixels on the
    neck plate (not under the moved head layer or strand) that are clearly darker than the skin around them
    (more than 18 below the 9x9 median) are inpainted from the skin around them."""
    x0, y0, x1, y1 = box
    L = C.lum(out).astype(np.float32)
    med = cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 9).astype(np.float32)
    plate = (dbg['A_head'] < 0.05) & (dbg['Aj'] < 0.05) & dbg['N2'] & ~C.dilate(dbg['Bpoly'], 2)
    m = plate & (L < med - 18) & (med > 150)
    z = np.zeros(m.shape, bool); z[y0:y1, x0:x1] = True; m &= z
    if not m.any():
        return out, 0
    res = cv2.inpaint(out, (C.dilate(m, 1) & plate & z).astype(np.uint8) * 255, 2, cv2.INPAINT_TELEA)
    return res, int(m.sum())


def collarbones(img, can, view, k, clip=None):
    """opt_E.collarbones; with `clip` (a box), the strokes are kept out of that box (G: the throat box, so the
    stronger strokes' inner ends stay out of the throat and add no edges there)."""
    if not clip:
        return opt_E.collarbones(img, can, view, k)
    saved = C.skinmask_wide
    x0, y0, x1, y1 = clip
    def sk(a):
        m = saved(a).copy(); m[y0:y1, x0:x1] = False
        return m
    C.skinmask_wide = sk
    try:
        return opt_E.collarbones(img, can, view, k)
    finally:
        C.skinmask_wide = saved


def declared(view):
    return opt_E.declared(view) + [opt_D.LIFT_ROI[view]]


def head_scale(view, can, a, p, fp, log):
    s = p['s']
    if view == 'front':
        F = face_field.front(fp)
        cw = F.fwd(np.array([842.0]), np.array([507.0]))
        chin_w = (842.0, float(cw[1][0]))
        anchor = FC.eff_anchor(chin_w, (842.0, 507.0), s)
        info = {}
        def post(full):
            u8 = np.clip(np.rint(full), 0, 255).astype(np.uint8)
            u8, bow = opt_E.bow_line(u8, p['bow_line'], 0)
            u8, nsp = opt_E.jaw_specks(u8, can, 0)
            info.update(bow_line_ctrl=bow, jaw_specks_fixed_px=nsp)
            return u8.astype(np.float32)
        keep = front_layer_keep(can, info)
        with PostWarp(post, a), FC.HeadWarpHook(HS, F, stamps=FC.STAMPS['front']), AlphaPre(keep):
            out, hl = HSCD.head_scale_front(a, can, s=s, anchor=anchor)
        out, nfix = opt_C.neck_rim_restore(out, can)
        log.update(info); log['neck_rim_px_restored'] = nfix
        log['chin_warped_full_size'] = [round(v, 2) for v in chin_w]
        log['anchor_eff'] = [round(v, 2) for v in anchor]
        log['chin_pre_lift'] = 507.0
    else:
        F = face_field.profile(fp)
        cw = F.fwd(np.array([794.0]), np.array([493.0]))
        corner_w = (float(cw[0][0]), float(cw[1][0]))
        dst = HS.map_pt((794.0, 493.0), s, (840.0, 490.0))
        anchor = FC.eff_anchor(corner_w, dst, s)
        with FC.HeadWarpHook(HS, F, stamps=FC.STAMPS['hisleft']):
            out, hl, dbg = HSCD.head_scale_hisleft(a, can, s=s, anchor=anchor)
        chw = F.fwd(np.array([728.0]), np.array([505.0]))
        chin_sheet = (anchor[0] + s * (chw[0][0] - anchor[0]), anchor[1] + s * (chw[1][0] - anchor[1]))
        log['corner_warped_full_size'] = [round(v, 2) for v in corner_w]
        log['corner_on_sheet_pre_lift'] = [round(v, 2) for v in dst]
        log['anchor_eff'] = [round(v, 2) for v in anchor]
        log['chin_pre_lift'] = round(float(chin_sheet[1]), 2)
        log['_dbg'] = dbg
        out, npx = nape_patch(out, a, can, s, anchor)
        log['nape_hair_over_choker_px'] = npx
        out, ngh = neck_ghosts(out, dbg)
        log['neck_ghost_px_cleaned'] = ngh
    log['head'] = {k: v for k, v in hl.items() if k in ('scale', 'strand', 'nape_refill_px', 'nape_seam_px',
                                                         'throat_top_new', 'crown_before')}
    return out, F, anchor


def build(view, ID, p=None, fp=None):
    p = PRM[ID] if p is None else p
    fp = face_field.PARAMS[ID] if fp is None else fp
    can = base.load_base(view)
    log = {'params': p, 'face_params': fp}
    a = opt_E.face_prep(view, can, p, log)
    out, F, anchor = head_scale(view, can, a, p, fp, log)
    out, cb = collarbones(out, can, view, p['collar'], p.get('collar_clip'))
    log['collarbone_strokes'] = cb
    pre = out.copy()
    out, dy = LF.lift(out, view, p['neck'], log)
    log['chin_on_sheet'] = round(log['chin_pre_lift'] - p['neck'], 2)
    return can, a, pre, out, dy, anchor, log


def full_size_face(view, ID, p=None, fp=None):
    """The full-size face for the face guards: E's own path (whole head moved up by the chin lengthening with no
    resampling, so the longer chin lands on the base chin) with this option's face numbers."""
    p = dict(PRM[ID] if p is None else p); fp = face_field.PARAMS[ID] if fp is None else fp
    can = base.load_base(view); log = {}
    a = opt_E.face_prep(view, can, p, log)
    saved = opt_E.ID
    out, F = opt_E.head_step(view, can, a, p, fp, log)
    if view == 'front':
        out, _ = opt_E.bow_line(out, p['bow_line'], p['lift'])
    return out


def main(ID):
    import femme_guards_s as FGS, importlib.util
    spec = importlib.util.spec_from_file_location('af_sheet', base.AF + '/tools/sheet.py')
    sheet = importlib.util.module_from_spec(spec); spec.loader.exec_module(sheet)
    from scipy import ndimage as ndi
    OUT = base.AF + '/options/' + ID
    os.makedirs(OUT, exist_ok=True)
    report, glog = {}, {}
    p, fp = PRM[ID], face_field.PARAMS[ID]
    for view in ('front', 'hisleft'):
        can, a, pre, img, dy, anchor, log = build(view, ID)
        log.pop('_dbg', None)
        ff = full_size_face(view, ID)
        gr = FGS.run(view, img, pre, can, ff, declared(view), p, fp, anchor, dy, log)
        if not gr['all_ok']:
            opt_E.jdump(gr, '/dev/shm/af/%s_%s_guards_FAILED.json' % (ID, view))
            raise SystemExit('femme guard failed for %s %s: %s' % (ID, view, [k for k, v in gr.items() if isinstance(v, dict) and v.get('ok') is False]))
        C.save(img, OUT + '/%s.png' % view)
        d = (img != can).any(-1)
        C.save_any((d * 255).astype(np.uint8), OUT + '/diff_%s.png' % view)
        amp = np.clip(np.abs(img.astype(np.int16) - can.astype(np.int16)).max(-1) * 6, 0, 255).astype(np.uint8)
        C.save_any(amp, OUT + '/diff_%s_x6.png' % view)
        fig = C.figmask(can, 18)[:900]; lab, n = ndi.label(fig)
        big = lab == (np.argmax(ndi.sum(fig, lab, range(1, n + 1))) + 1); xs = np.where(big.any(0))[0]
        x0, x1 = max(0, xs.min() - 10), min(C.W, xs.max() + 11)
        C.save_any(img[0:900, x0:x1], OUT + '/check_%s_head_shoulders.png' % view)
        log['changed_px'] = int(d.sum()); log['changed_px_y_ge_1000'] = int(d[1000:].sum())
        report[view] = log; glog[view] = gr
        print(ID, view, 'saved; guards all ok; changed px', int(d.sum()), 'y>=1000 changed', int(d[1000:].sum()))
    opt_E.jdump(report, OUT + '/build_log.json')
    opt_E.jdump(glog, OUT + '/femme_guards.json')
    sheet.make(ID, OUT)
