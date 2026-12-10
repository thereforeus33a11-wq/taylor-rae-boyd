def view_masks(clothed, bare, view=None, exclude_polys=None):
    """Masks shared by the whole pipeline, all derived from the images:

    vis_bare, vis_clothed  skin where a dot may show (no ink, rim band, hair, clothing). Pixels that are
                           identical in both images get the same value in both, so the one freckle
                           layer gives identical pixels there.
    tan                    soft tan-ness of the bare image (1 = tan)
    occ_clothed            skin of the bare image that the clothed image hides (garments, garment ink)
    hem                    skin-side edge of every garment in the clothed image (1.5 px wide)
    tan_step               the tan lines (pale/tan boundary) of the bare image, inside the skin
    ink                    ink lines of the bare image (outline, cleft, fold, creases)
    lines_bare, lines_clothed, same
    """
    H, W = bare.shape[:2]
    skin_b = skin_mask(bare)
    skin_c = skin_mask(clothed)
    tan = tan_map(bare, skin_b)
    lines_b = line_mask(bare)
    lines_c = line_mask(clothed) | lines_b
    hair_b = hair_mask(bare, 1)
    vis_b = skin_b & ~lines_b & ~hair_b
    vis_c = skin_c & ~lines_c & skin_b & ~hair_mask(clothed, 1)
    for ex in (exclude_polys or []):
        pm = poly_mask((H, W), ex)
        vis_b &= ~pm
        vis_c &= ~pm
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    vis_c = np.where(same, vis_b, vis_c & vis_b)
    occ = vis_b & ~vis_c
    occ = cv2.morphologyEx(occ.astype(np.uint8), cv2.MORPH_OPEN, disk(1)).astype(bool) | (occ & ~same)
    hem = vis_c & (edt(occ) <= 1.5)
    traw = tan_map(bare, None) > 0.5
    interior = cv2.erode((fill_small_holes(skin_b, 60, bare) & ~hair_b).astype(np.uint8), disk(3)).astype(bool)
    step = (traw ^ cv2.erode(traw.astype(np.uint8), disk(1)).astype(bool)) & interior
    n, lab, st, _ = cv2.connectedComponentsWithStats(step.astype(np.uint8), 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, 4] >= 20
    step = keep[lab]
    return dict(vis_bare=vis_b, vis_clothed=vis_c, tan=tan, lines_bare=lines_b, lines_clothed=lines_c,
                occ_clothed=occ, hem=hem, tan_step=step, ink=lines_b, same=same)


# ----------------------------------------------------------------------------------------------
# fitting a dot field to the images (applies to BOTH images, so they keep sharing one field)
# ----------------------------------------------------------------------------------------------
def fit_to_clothing(dots, masks, clear=None, max_shift=4.0):
    """A dot that a garment edge would cut in the clothed image is moved (in the field, so in both
    images) just out from under the edge, or just under it, whichever is nearer: the clothed image
    never shows a dot clipped by a hem, and there is no empty strip along the hem either.
    Returns (dots, n_moved, n_dropped)."""
    if clear is None:
        clear = CAL["clear_px_clothing"]
    occ = masks["occ_clothed"]
    if not occ.any() or len(dots) == 0:
        return dots, 0, 0
    d_out = edt(occ)
    d_in = edt(~occ)
    sdist = (d_out - d_in).astype(np.float32)
    near = d_out < clear + 0.5
    sm = cv2.GaussianBlur(sdist, (0, 0), 1.5)
    gy, gx = np.gradient(sm)
    H, W = occ.shape
    D = np.array(dots, np.float32, copy=True)
    keep = np.ones(len(D), bool)
    moved = 0
    for i in range(len(D)):
        x, y = float(D[i, 0]), float(D[i, 1])
        xi, yi = min(max(int(x), 0), W - 1), min(max(int(y), 0), H - 1)
        if abs(sdist[yi, xi]) > 8:
            continue
        m, x0, y0, foot = dot_footprint(D[i])
        n, nn_ = _footprint_hits(foot, x0, y0, near)
        if n == 0 or nn_ == 0:
            continue
        _, no = _footprint_hits(foot, x0, y0, occ)
        if no == n:
            continue                          # fully under the garment: hidden in clothed
        g = np.array([gx[yi, xi], gy[yi, xi]], np.float64)
        g = g / (np.linalg.norm(g) + 1e-9)
        sgn = 1.0 if no < 0.5 * n else -1.0   # mostly visible -> out from under the edge, else under it
        ok = False
        for step in np.arange(0.5, max_shift + 0.01, 0.5):
            row = D[i].copy()
            row[0], row[1] = x + sgn * step * g[0], y + sgn * step * g[1]
            m, x0, y0, foot = dot_footprint(row)
            if sgn > 0:
                n, nn_ = _footprint_hits(foot, x0, y0, near)
                ok = nn_ == 0
            else:
                n, no = _footprint_hits(foot, x0, y0, occ)
                ok = no == n
            if ok:
                D[i] = row
                moved += 1
                break
        if not ok:
            keep[i] = False
    return D[keep], moved, int((~keep).sum())


def _drawn_mask_idx(D, ko):
    """Indices of dots whose footprint is clear of the keep-out mask (= drawn by render_layer)."""
    out = []
    for i, row in enumerate(D):
        m, x0, y0, foot = dot_footprint(row)
        n, hit = _footprint_hits(foot, x0, y0, ko)
        if n == int(foot.sum()) and n > 0 and hit == 0:
            out.append(i)
    return np.array(out, int)


def _clusters(xy, link=6.0):
    """Single-linkage groups of points closer than `link` px. Returns a list of index arrays."""
    n = len(xy)
    if n == 0:
        return []
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    d2 = ((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)
    ii, jj = np.nonzero(np.triu(d2 < link * link, 1))
    for a, b in zip(ii, jj):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    groups = {}
    for a in range(n):
        groups.setdefault(find(a), []).append(a)
    return [np.array(g, int) for g in groups.values()]


def find_line_clusters(xy, line_dist, link=6.0, min_size=3, near=12.0):
    """Clumps (>= min_size dots chained within `link` px) whose centroid is within `near` px of a
    tan step or garment edge."""
    H, W = line_dist.shape
    bad = []
    for g in _clusters(xy, link):
        if len(g) < min_size:
            continue
        c = xy[g].mean(0)
        if line_dist[min(max(int(c[1]), 0), H - 1), min(max(int(c[0]), 0), W - 1)] < near:
            bad.append(g)
    return bad


def find_rows(xy, line_mask_, within=50.0, band=4.0, span=50.0, min_n=5, max_angle=20.0):
    """Rows of dots parallel to a line: >= min_n dots within +-band px of a straight line through a
    dot, running parallel (within max_angle deg) to the nearest tan step / garment edge, spread over
    at most `span` px, all within `within` px of that line. Returns a list of index arrays."""
    if len(xy) < min_n or not line_mask_.any():
        return []
    H, W = line_mask_.shape
    dl = edt(line_mask_)
    sm = cv2.GaussianBlur(dl.astype(np.float32), (0, 0), 3.0)
    gy, gx = np.gradient(sm)
    xi = np.clip(xy[:, 0].astype(int), 0, W - 1)
    yi = np.clip(xy[:, 1].astype(int), 0, H - 1)
    near = dl[yi, xi] < within
    nv = np.stack([gx[yi, xi], gy[yi, xi]], 1)
    nv = nv / (np.linalg.norm(nv, axis=1, keepdims=True) + 1e-9)
    rows = []
    cosmax = math.cos(math.radians(max_angle))
    for i in np.nonzero(near)[0]:
        t = np.array([-nv[i, 1], nv[i, 0]])
        d = xy - xy[i]
        along = d @ t
        perp = d @ nv[i]
        sel = near & (np.abs(perp) <= band) & (np.abs(along) <= span / 2)
        sel &= np.abs(nv @ nv[i]) >= cosmax
        if sel.sum() >= min_n:
            rows.append(np.nonzero(sel)[0])
    # merge overlapping detections
    out = []
    for r in sorted(rows, key=len, reverse=True):
        if not any(len(set(r) & set(o)) >= 3 for o in out):
            out.append(r)
    return out


def find_lone(xy, dens_at, max_nn=30.0, sparse=3.0):
    """Dots in a sparse part of the field (expected < `sparse` per 50x50) with no neighbour within
    max_nn px: they read as dust or a speck, not as freckles."""
    if len(xy) == 0:
        return np.zeros(0, int)
    if len(xy) == 1:
        return np.array([0]) if dens_at[0] < sparse else np.zeros(0, int)
    nn, _ = _nn(xy)
    return np.nonzero((nn > max_nn) & (dens_at < sparse))[0]


def tidy_dots(D, dens, masks, kind, seed, max_iter=6):
    """Make one area's dot field fit the images (both images keep sharing it):
      1. dots cut by a garment edge in the clothed image move fully out from under it or fully under it;
      2. light-dusting areas (kind 'shoulder'): clumps of 3+ dots on a tan step or garment edge, rows of
         dots parallel to one, and lone specks are re-placed by the density (or dropped);
      3. any kind: lone specks where the field is sparse are dropped.
    Deterministic for a given seed. Returns (dots, info)."""
    rng = np.random.default_rng(int(seed) + 101)
    info = dict(moved_hem=0, dropped_hem=0, replaced_clusters=0, replaced_rows=0, dropped_lone=0)
    D, mv, dr = fit_to_clothing(D, masks)
    info["moved_hem"], info["dropped_hem"] = mv, dr
    H, W = dens.shape
    ko_b = keepout_mask(masks["vis_bare"])
    lines = masks["hem"] | masks["tan_step"]
    ldist = edt(lines)
    lam = np.where(ldist < 12, 0, dens).astype(np.float64)    # re-placed dots go by density, off the lines

    def replace(idx):
        nonlocal D
        if len(idx) == 0:
            return
        P = _sample_positions(lam, len(idx), rng)
        for k, i in enumerate(idx):
            if k < len(P):
                D[i, 0], D[i, 1] = P[k]
    for it in range(max_iter):
        changed = False
        kb = _drawn_mask_idx(D, ko_b)
        xy = D[kb, :2].astype(np.float64)
        if kind == "shoulder" and len(kb):
            for g in find_line_clusters(xy, ldist):
                order = g[np.argsort(-D[kb[g], 2])]
                replace(kb[order[1:]])                 # keep one dot of the clump, re-place the rest
                info["replaced_clusters"] += len(order) - 1
                changed = True
            for r in find_rows(xy, lines):
                replace(kb[r[2:]])                     # keep two, re-place the rest
                info["replaced_rows"] += len(r) - 2
                changed = True
        if changed:
            D, mv, dr = fit_to_clothing(D, masks)
            continue
        # lone specks in sparse parts, in each image separately (clothed shows only part of the field)
        drop = set()
        for vis in (masks["vis_bare"], masks["vis_clothed"]):
            ko = keepout_mask(vis)
            k = _drawn_mask_idx(D, ko)
            if len(k) == 0:
                continue
            xy = D[k, :2].astype(np.float64)
            da = dens[np.clip(xy[:, 1].astype(int), 0, H - 1), np.clip(xy[:, 0].astype(int), 0, W - 1)]
            for j in find_lone(xy, da):
                drop.add(int(k[j]))
        if drop:
            keep = np.ones(len(D), bool)
            keep[list(drop)] = False
            D = D[keep]
            info["dropped_lone"] += len(drop)
            continue
        break
    return D, info


# ----------------------------------------------------------------------------------------------
# regions and lines for the stats (derived from the images; the json polylines are not used)
# ----------------------------------------------------------------------------------------------
def build_view(view, shape, bare_img=None):
    """Density map and raw (untidied) dots for every area of a view definition. dict area -> (dens, dots)."""
    out = {}
    for name, area in view["areas"].items():
        dens = area_density(area, shape, bare_img)
        dots = sample_dots(dens, int(area["seed"]), kind=area.get("kind", "butt"), **area.get("sample", {}))
        out[name] = (dens, dots)
    return out


def _side_dist(step, side):
    """Distance (px) from a line mask, for pixels on `side` (bool) of it."""
    d = edt(step)
    return np.where(side, d, np.inf)


def view_regions(view, shape, masks=None):
    """Named stat regions per area: 'support', and for buttocks
       crescent   pale skin visible in the clothed image (the canon crescent)
       tan_near   tan skin 0-34 px past the tan step
       tan_far    tan skin more than 40 px past the tan step
       upper      polygon: top of the buttock (light sprinkle)
       mid        polygon: mid cheek, between the crescent and the top
     for shoulders: 'arm' = tan skin past the sleeve tan step. Without masks, json polygons are used."""
    regs = {}
    for name, a in view["areas"].items():
        sup, _ = area_masks(a, shape)
        regs[name] = sup
        for k in ("upper", "mid"):
            if a.get(k):
                regs[name + ":" + k] = poly_mask(shape, a[k]) & sup
        if masks is not None:
            tan = masks["tan"]
            vb, vc = masks["vis_bare"], masks["vis_clothed"]
            dstep = edt(masks["tan_step"])
            if a.get("kind", "butt") == "butt":
                regs[name + ":crescent"] = sup & vc & (tan < 0.5)
                regs[name + ":tan_near"] = sup & vb & (tan >= 0.5) & (dstep <= 34)
                regs[name + ":tan_far"] = sup & vb & (tan >= 0.5) & (dstep > 40)
            else:
                regs[name + ":arm"] = sup & vb & (tan >= 0.5)
        elif a.get("crescent"):
            regs[name + ":crescent"] = poly_mask(shape, a["crescent"]) & sup
    return regs


def view_lines(view, masks=None, shape=None):
    """Line masks per area: hem, tan_step, ink (derived from the images, restricted to the area), plus
    the json fold / cleft polylines (fold: no dot within 3 px)."""
    out = {}
    for name, a in view["areas"].items():
        if masks is not None:
            sup, _ = area_masks(a, masks["hem"].shape)
            near = cv2.dilate(sup.astype(np.uint8), disk(30)).astype(bool)
            out[name + ":hem"] = masks["hem"] & near
            out[name + ":tan_step"] = masks["tan_step"] & near
            out[name + ":ink"] = masks["ink"] & near
        else:
            for k in ("tan_line", "hem", "outline", "sleeve_line"):
                if a.get(k):
                    out[name + ":" + k] = a[k]
        for k in ("cleft", "fold"):
            if a.get(k):
                out[name + ":" + k] = a[k]
    return out


def inhom_nn_index(xy, dens, region, n_sim=24, seed=0):
    """Nearest-neighbour index against an INHOMOGENEOUS Poisson process on the same density map:
    mean NN distance of the dots / mean NN of random points with the same count drawn from the map
    (restricted to `region`). 1 = random, < 1 clumped, > 1 even. Unlike Clark-Evans on the whole
    support, a density gradient does not read as clumping."""
    n = len(xy)
    if n < 10:
        return None
    lam = np.where(region, dens, 0).astype(np.float64)
    if lam.sum() <= 0:
        return None
    rng = np.random.default_rng(seed)
    ref = []
    for _ in range(n_sim):
        P = _sample_positions(lam, n, rng)
        ref.append(np.nanmean(_nn(P)[0]))
    return float(np.nanmean(_nn(np.asarray(xy, np.float64))[0]) / np.mean(ref))


def along_line_cv(dens, step, side, region, offset=30.0, tol=3.0):
    """Coefficient of variation of the density map sampled along a curve `offset` px from a line, on
    `side` of it (inside region). A field whose density stays flat along a tan line reads as a band."""
    d = edt(step)
    sel = region & side & (np.abs(d - offset) <= tol)
    v = cv2.GaussianBlur(dens.astype(np.float32), (0, 0), 4)[sel]
    if len(v) < 30 or v.mean() <= 0:
        return None
    return float(v.std() / v.mean())


def step_ratio(dens, step, side_a, region, band=12.0):
    """Mean map density 0-band px on side_a of a line / 0-band px on the other side (1 = no step)."""
    d = edt(step)
    a = region & side_a & (d <= band)
    b = region & ~side_a & (d <= band)
    if a.sum() < 30 or b.sum() < 30:
        return None
    mb = float(dens[b].mean())
    return float(dens[a].mean()) / mb if mb > 0 else None


def isolated_specks(logm, mask=None, min_drop=0.025, frac=0.25):
    """Count changed pixels darker than `min_drop` (fraction) whose 8 neighbours are all under `frac` of
    their darkening: a dot that renders as a single hard pixel."""
    dr = 1.0 - np.exp(logm.mean(-1))
    if mask is not None:
        dr = np.where(mask, dr, 0)
    nb = cv2.dilate(dr, np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], np.uint8))
    return int(((dr > min_drop) & (nb < frac * dr)).sum())


def view_stats(view, dots_by_area, densities=None, shape=None, rendered=None, masks=None):
    """Stats per area (dot list) and, if `rendered` = dict(clothed=(before, after, vis), bare=(...)) is
    given, detector-measured visible-dot numbers in the rendered images (what a viewer sees at 1x)."""
    shape = shape or tuple(view["shape"])
    regs = view_regions(view, shape, masks)
    lines = view_lines(view, masks)
    out = {}

    def sub(d, name):
        return {k.split(":", 1)[1] if ":" in k else "support": m for k, m in d.items() if k.split(":")[0] == name}
    for name, a in view["areas"].items():
        D = dots_by_area[name]
        rg, ln = sub(regs, name), sub(lines, name)
        dens = densities.get(name) if densities else None
        out[name] = stats(D, rg, ln, density=dens)
        if dens is not None:
            out[name]["expected_dots"] = float(dens.sum() / WIN_AREA)
            out[name]["density_peak"] = float(dens.max())
    if rendered:
        for img_name, (before, after, vis) in rendered.items():
            for name, a in view["areas"].items():
                for rname, m in sub(regs, name).items():
                    mm = m & vis
                    if mm.sum() < 200:
                        continue
                    det_all = detect_dots(after, mm, min_contrast=8, max_d=6)
                    det0 = detect_dots(before, mm, min_contrast=8, max_d=6)
                    if det0:   # features already there before the render (shading marks) are not freckles
                        p0 = np.array([[d["x"], d["y"]] for d in det0])
                        det = [d for d in det_all if np.min(np.hypot(p0[:, 0] - d["x"], p0[:, 1] - d["y"])) > 2.0]
                    else:
                        det = det_all
                    xy = np.array([[d["x"], d["y"]] for d in det]).reshape(-1, 2)
                    wd = window_density(xy, mm)
                    con = [d["contrast"] for d in det]
                    out[name].setdefault("visible_1x", {}).setdefault(img_name, {})[rname] = dict(
                        detected=len(det), detected_before=len(det0), area_px=int(mm.sum()),
                        mean_per50=len(det) / max(mm.sum(), 1) * WIN_AREA,
                        win_max=wd["max"], win_p90=wd["p90"], win_median=wd["median"], win_at=wd["at"],
                        d_median=float(np.median([d["d"] for d in det])) if det else None,
                        contrast_median=float(np.median(con)) if con else None,
                        contrast_p25=float(np.percentile(con, 25)) if con else None)
    return out


def hair_mask(img, grow=2):
    """Blonde hair (and its shadow tones) where it overlaps the skin areas: G/R above any skin tone
    (pale skin <= 0.85, its highlight ovals ~0.875, hair >= 0.89). Shadowed hair can fall below this:
    the views protect it with `erase_protect` polygons."""
    a = img[..., :3].astype(np.float32)
    m = (a[..., 1] / (a[..., 0] + 1e-3) > 0.885).astype(np.uint8)
    return cv2.dilate(m, disk(grow)).astype(bool) if grow else m.astype(bool)


def protect_mask(view, shape):
    """Union of the view's erase_protect polygons (hair and anything else nothing may change)."""
    m = np.zeros(shape[:2], bool)
    for poly in view.get("erase_protect", []):
        m |= poly_mask(shape, poly)
    return m


def erase_view(view, clothed, bare, seed=0):
    """Remove the old body freckles inside the view's erase polygons from both images.
    Skin that was identical in both images stays identical. Never apply this to an image that already
    carries freckles14 dots: use unrender() with the saved layer, or start from the clean image."""
    H, W = bare.shape[:2]
    er = np.zeros((H, W), bool)
    for poly in view.get("erase", []):
        er |= poly_mask((H, W), poly)
    er &= ~protect_mask(view, (H, W))
    same = np.abs(clothed[..., :3].astype(int) - bare[..., :3].astype(int)).max(-1) <= 2
    sb = fill_small_holes(skin_mask(bare), 60, bare) & ~hair_mask(bare)
    sc = fill_small_holes(skin_mask(clothed), 60, clothed) & ~hair_mask(clothed)
    bare_c, rem_b = erase_dots(bare, er & sb, seed=seed)
    clo_c, rem_c = erase_dots(clothed, er & sc, seed=seed + 1)
    # only where the bare erase actually changed a pixel of identical skin (never touch other pixels)
    chg_b = np.abs(bare_c.astype(int) - bare[..., :3].astype(int)).max(-1) > 0
    clo_c = np.where((same & chg_b)[..., None], bare_c, clo_c)
    return clo_c, bare_c, rem_c | (rem_b & same), rem_b


def check_shapes(view, clothed, bare):
    exp = tuple(view["shape"])
    if clothed.shape[:2] != bare.shape[:2]:
        raise ValueError(f"clothed {clothed.shape[:2]} and bare {bare.shape[:2]} differ in size")
    if bare.shape[:2] != exp:
        raise ValueError(f"image size {bare.shape[:2]} does not match the view's shape {exp}: the maps in "
                         f"maps/{view['name']}.json are for {exp}. Move the polygons to the new geometry "
                         f"(README 'Adapting the maps'), set 'shape', then run "
                         f"`freckles14.py maps --view ... --shape H,W`.")


def apply_view(view, clothed, bare, erase=True, maps_dir=None, dots=None):
    """Full pipeline for one view: erase old body freckles, build (or load, if not stale) each area's
    density map, sample its dots, fit them to the images, render ONE freckle layer and multiply it into
    both images, and compute stats.
    dots: dict area -> N x 9 array to reuse a saved field instead of sampling (no refit).
    Returns dict(clothed, bare, clean_clothed, clean_bare, dots{area}, dens{area}, stats, summary, masks,
    layer, tidy{area}, ...)."""
    check_shapes(view, clothed, bare)
    shape = bare.shape[:2]
    if erase:
        cc, cb, rem_c, rem_b = erase_view(view, clothed, bare)
    else:
        cc, cb = clothed[..., :3].copy(), bare[..., :3].copy()
        rem_c = rem_b = np.zeros(shape, bool)
    masks = view_masks(cc, cb, view, view.get("exclude_visible"))
    avoid = edt(masks["hem"] | masks["tan_step"]) < 4
    dens, dts, tidy = {}, {}, {}
    for name, a in view["areas"].items():
        dm = load_area_map(maps_dir, view, name, shape)
        dens[name] = dm if dm is not None else area_density(a, shape)
        if dots and name in dots:
            dts[name] = np.asarray(dots[name], np.float32)
            tidy[name] = dict(reused=True)
        else:
            kind = a.get("kind", "butt")
            D = sample_dots(dens[name], int(a["seed"]), kind=kind, avoid=avoid, **a.get("sample", {}))
            dts[name], tidy[name] = tidy_dots(D, dens[name], masks, kind, int(a["seed"]))
    allD = np.concatenate([dts[n] for n in view["areas"]], 0) if dts else np.zeros((0, len(DOT_FIELDS)))
    res = apply_pair(cc, cb, allD, masks=masks)
    st = view_stats(view, dts, dens, shape, rendered=dict(clothed=(cc, res["clothed"], masks["vis_clothed"]),
                                                            bare=(cb, res["bare"], masks["vis_bare"])),
                    masks=masks)
    # which dots survived in each image (indices into allD); line checks on the dots actually drawn
    off = 0
    regs, lns = view_regions(view, shape, masks), view_lines(view, masks)
    tan = masks["tan"]
    dstep = edt(masks["tan_step"])
    docc = edt(masks["occ_clothed"])
    for name, a in view["areas"].items():
        n = len(dts[name])
        kb, kc = res["kept_bare"], res["kept_clothed"]
        st[name]["drawn_bare"] = int(((kb >= off) & (kb < off + n)).sum())
        st[name]["drawn_clothed"] = int(((kc >= off) & (kc < off + n)).sum())
        st[name]["tidy"] = tidy[name]
        locb = (kb[(kb >= off) & (kb < off + n)] - off).astype(int)
        locc = (kc[(kc >= off) & (kc < off + n)] - off).astype(int)
        rg = {k.split(":", 1)[1] if ":" in k else "support": m for k, m in regs.items() if k.split(":")[0] == name}
        ln = {k.split(":", 1)[1]: v for k, v in lns.items() if k.split(":")[0] == name}
        for tag, loc in (("bare", locb), ("clothed", locc)):
            sd = stats(dts[name], rg, ln, kept=loc)
            st[name]["drawn_%s_lines" % tag] = {k: dict(within3=v["within3"], within6=v["within6"],
                                                        hugging_ratio=v["hugging_ratio"])
                                                for k, v in sd["lines"].items()}
        D = dts[name][locb] if len(locb) else np.zeros((0, len(DOT_FIELDS)), np.float32)
        xi = np.clip(D[:, 0].astype(int), 0, shape[1] - 1)
        yi = np.clip(D[:, 1].astype(int), 0, shape[0] - 1)
        on_tan = tan[yi, xi] > 0.5
        st[name]["drawn_bare_on_tan"] = int(on_tan.sum())
        st[name]["drawn_bare_tan_reach_px"] = float(dstep[yi, xi][on_tan].max()) if on_tan.any() else 0.0
        st[name]["drawn_bare_dark_share"] = float((D[:, 5] > 0.75).mean()) if len(D) else 0.0
        sup = rg["support"]
        st[name]["inhom_nn_index"] = inhom_nn_index(D[:, :2], dens[name], sup & masks["vis_bare"],
                                                    seed=int(a["seed"]))
        # clothed image: drawn dots next to the garment edge vs a little further away (no empty strip)
        Dc = dts[name][locc] if len(locc) else np.zeros((0, len(DOT_FIELDS)), np.float32)
        vc = sup & masks["vis_clothed"]
        dd = docc[np.clip(Dc[:, 1].astype(int), 0, shape[0] - 1), np.clip(Dc[:, 0].astype(int), 0, shape[1] - 1)]
        a_near, a_mid = float((vc & (docc < 6)).sum()), float((vc & (docc >= 6) & (docc < 20)).sum())
        n_near, n_mid = float((dd < 6).sum()), float(((dd >= 6) & (dd < 20)).sum())
        st[name]["clothed_hem_band_ratio"] = ((n_near / a_near) / (n_mid / a_mid)
                                             if a_near > 100 and a_mid > 100 and n_mid >= 5 else None)
        # map shape against the lines: steps across them, and flatness along the tan step
        reg_b = sup & masks["vis_bare"]
        st[name]["map_step_hem"] = step_ratio(dens[name], masks["hem"] & sup, masks["vis_clothed"], reg_b)
        st[name]["map_step_tan"] = step_ratio(dens[name], masks["tan_step"] & sup, tan < 0.5, reg_b)
        st[name]["map_cv_along_tan_pale30"] = along_line_cv(dens[name], masks["tan_step"] & sup, tan < 0.5, reg_b)
        st[name]["map_cv_along_tan_tan30"] = along_line_cv(dens[name], masks["tan_step"] & sup, tan >= 0.5, reg_b)
        off += n
    summary = {n: dict(dots=st[n]["count"], drawn_bare=st[n]["drawn_bare"], drawn_clothed=st[n]["drawn_clothed"],
                       visible_1x=st[n].get("visible_1x")) for n in view["areas"]}
    return dict(clothed=res["clothed"], bare=res["bare"], clean_clothed=cc, clean_bare=cb, dots=dts, dens=dens,
                stats=st, summary=summary, masks=masks, removed_clothed=rem_c, removed_bare=rem_b,
                alpha_clothed=res["alpha_clothed"], alpha_bare=res["alpha_bare"], layer=res["layer"],
                tidy=tidy)


# acceptance thresholds (README "Acceptance checks"); visible numbers are the 1x detector's
ACCEPT = dict(
    butt_crescent_mean=(28.0, 45.0),      # clothed crescent, visible dots / 50x50 (comic 25-37)
    butt_crescent_winmax=60.0,            # densest 50x50 window in the clothed crescent
    butt_mid_mean=(11.0, 24.0),           # bare, mid cheek (between the crescent and the top)
    butt_upper_mean=(3.0, 9.0),           # bare, top of the buttock (spec: light sprinkle 3-8)
    butt_tan_near=(12.0, 25.0),           # bare, 0-34 px onto the tan (comic 15-25)
    butt_tan_far_max=10.0,                # bare, > 40 px onto the tan
    butt_pair_tan_near_ratio=0.30,        # back view: the two cheeks' tan_near within +-30%
    dot_d_median=(1.8, 2.8),              # visible half-max diameter px (comic 1.95-2.26)
    contrast_pale=(25.0, 40.0),           # visible peak luminance drop, clothed crescent (pale) (comic 27-32)
    contrast_tan_over_pale=(0.6, 0.9),    # tan_near / crescent contrast (comic 0.75-0.82)
    inhom_nn=(0.75, 1.15),                # NN index vs Poisson on the same map: random to a little clumped
    inhom_nn_shoulder=(0.55, 1.15),
    touching_share=(0.08, 0.50),          # dense crescent: many touching / in small clumps
    hugging_max=1.8,                      # drawn dots within 6 px of a hem / tan step / ink line vs 6-24 px
    stencil_max=0.75,                     # density iso-lines vs hem / tan step (1 = parallel, ~0.64 unrelated)
    map_step=(0.8, 1.25),                 # map density 0-12 px either side of a hem or tan step
    cv_along_tan_min=0.35,                # map density 30 px above the tan step must vary along it
    hem_band_min=0.8,                     # clothed: drawn dots 0-6 px from a garment edge vs 6-20 px
    butt_on_tan_min=5,                    # the field carries onto the tan below the crescent
    shoulder_mean_max=12.0,               # light dusting (bare, visible / 50x50)
    shoulder_winmax=25.0,
    shoulder_drawn_min=6,
    shoulder_on_tan_min=3,                # carries across the sleeve tan line ...
    shoulder_tan_reach_min=15.0,          # ... at least this far past it (px)
    shoulder_dark_share_max=0.20,
)


def acceptance(view, res, clothed_in=None, bare_in=None):
    """Pass/fail list for one apply_view() result. Each item: dict(area, check, value, limit, ok).
    With the input images, also checks that nothing changed outside the erase polygons and the
    freckle supports (the face and every other part of the art stay byte-identical), that nothing
    changed inside erase_protect (hair), and that skin identical in both inputs is identical in both
    outputs."""
    A = ACCEPT
    out = []

    def add(area, check, value, limit, ok):
        out.append(dict(area=area, check=check, value=None if value is None else round(float(value), 3),
                        limit=limit, ok=bool(ok)))

    def rng(area, check, v, lim):
        add(area, check, v, list(lim), v is not None and lim[0] <= v <= lim[1])

    st = res["stats"]
    masks = res.get("masks")
    tidy_all = res.get("tidy", {})
    shape = res["bare"].shape[:2]
    dstep = edt(masks["tan_step"]) if masks is not None else None
    lines_all = (masks["hem"] | masks["tan_step"]) if masks is not None else None
    ldist = edt(lines_all) if masks is not None else None
    tan_near_vals = {}
    for name, a in view["areas"].items():
        s1 = st[name]
        vis = s1.get("visible_1x", {})
        kind = a.get("kind", "butt")
        for tag in ("bare", "clothed"):
            for ln, v in s1.get("drawn_%s_lines" % tag, {}).items():
                if ln in ("cleft", "fold") or (tag == "bare" and ln == "hem"):
                    continue          # the bare image has no hem; the clothed hem check is hem_band
                h = v["hugging_ratio"]
                if h is not None and v["within6"] >= 5:      # fewer dots than that are no evidence of a row
                    add(name, "hugging_ratio_drawn_%s:%s" % (tag, ln), h, A["hugging_max"], h <= A["hugging_max"])
        for ln, v in s1.get("lines", {}).items():
            if ln in ("hem", "tan_step") and v.get("stencil_field") is not None and v["stencil_field"] == v["stencil_field"]:
                add(name, "stencil_field:" + ln, v["stencil_field"], A["stencil_max"],
                    v["stencil_field"] <= A["stencil_max"])
            if ln == "fold":
                add(name, "dots_within_3px_of_fold", v["within3"], 0, v["within3"] == 0)
        nn_i = s1.get("inhom_nn_index")
        if nn_i is not None and s1.get("drawn_bare", 0) >= 40:
            rng(name, "inhom_nn_index", nn_i, A["inhom_nn"] if kind == "butt" else A["inhom_nn_shoulder"])
        hb = s1.get("clothed_hem_band_ratio")
        if hb is not None:
            add(name, "clothed_hem_band_ratio", hb, A["hem_band_min"], hb >= A["hem_band_min"])
        if kind == "butt":
            for k in ("map_step_hem", "map_step_tan"):
                if s1.get(k) is not None:
                    rng(name, k, s1[k], A["map_step"])
            cv = s1.get("map_cv_along_tan_pale30")
            if cv is not None:
                add(name, "map_cv_along_tan_pale30", cv, A["cv_along_tan_min"], cv >= A["cv_along_tan_min"])
            c = vis.get("clothed", {}).get("crescent")
            if c:
                rng(name, "visible_crescent_clothed_mean_per50", c["mean_per50"], A["butt_crescent_mean"])
                if c["win_max"]:
                    add(name, "visible_crescent_clothed_win_max", c["win_max"], A["butt_crescent_winmax"],
                        c["win_max"] <= A["butt_crescent_winmax"])
                rng(name, "visible_crescent_clothed_d_median", c["d_median"], A["dot_d_median"])
                rng(name, "visible_crescent_clothed_contrast_pale", c["contrast_median"], A["contrast_pale"])
            tn = vis.get("bare", {}).get("tan_near")
            if tn:
                rng(name, "visible_tan_near_bare_mean_per50", tn["mean_per50"], A["butt_tan_near"])
                tan_near_vals[name] = tn["mean_per50"]
                if c and tn.get("contrast_median") and c.get("contrast_median"):
                    rng(name, "contrast_tan_over_pale", tn["contrast_median"] / c["contrast_median"],
                        A["contrast_tan_over_pale"])
            tf = vis.get("bare", {}).get("tan_far")
            if tf:
                add(name, "visible_tan_far_bare_mean_per50", tf["mean_per50"], A["butt_tan_far_max"],
                    tf["mean_per50"] <= A["butt_tan_far_max"])
            for rn, key in (("upper", "butt_upper_mean"), ("mid", "butt_mid_mean")):
                u = vis.get("bare", {}).get(rn)
                if u:
                    rng(name, "visible_%s_bare_mean_per50" % rn, u["mean_per50"], A[key])
            ts = s1["regions"].get("crescent", {}).get("touching_share")
            if ts is not None:
                rng(name, "touching_share_crescent", ts, A["touching_share"])
            add(name, "drawn_bare_on_tan", s1.get("drawn_bare_on_tan"), A["butt_on_tan_min"],
                s1.get("drawn_bare_on_tan", 0) >= A["butt_on_tan_min"])
        else:
            b = vis.get("bare", {}).get("support")
            if b:
                add(name, "visible_bare_mean_per50", b["mean_per50"], A["shoulder_mean_max"],
                    b["mean_per50"] <= A["shoulder_mean_max"])
                add(name, "visible_bare_win_max", b["win_max"], A["shoulder_winmax"],
                    b["win_max"] <= A["shoulder_winmax"])
            add(name, "drawn_bare", s1.get("drawn_bare"), A["shoulder_drawn_min"],
                s1.get("drawn_bare", 0) >= A["shoulder_drawn_min"])
            add(name, "drawn_bare_on_tan", s1.get("drawn_bare_on_tan"), A["shoulder_on_tan_min"],
                s1.get("drawn_bare_on_tan", 0) >= A["shoulder_on_tan_min"])
            add(name, "drawn_bare_tan_reach_px", s1.get("drawn_bare_tan_reach_px"), A["shoulder_tan_reach_min"],
                s1.get("drawn_bare_tan_reach_px", 0) >= A["shoulder_tan_reach_min"])
            add(name, "drawn_bare_dark_share", s1.get("drawn_bare_dark_share"), A["shoulder_dark_share_max"],
                s1.get("drawn_bare_dark_share", 1) <= A["shoulder_dark_share_max"])
            # the light dusting must not clump on a line, form a row, or leave lone specks
            if masks is not None:
                D = res["dots"][name]
                for tag, key in (("bare", "vis_bare"), ("clothed", "vis_clothed")):
                    k = _drawn_mask_idx(D, keepout_mask(masks[key]))
                    xy = D[k, :2].astype(np.float64) if len(k) else np.zeros((0, 2))
                    nc = len(find_line_clusters(xy, ldist)) if len(xy) else 0
                    nr = len(find_rows(xy, lines_all)) if len(xy) else 0
                    da = res["dens"][name][np.clip(xy[:, 1].astype(int), 0, shape[0] - 1),
                                           np.clip(xy[:, 0].astype(int), 0, shape[1] - 1)] if len(xy) else np.zeros(0)
                    nl = len(find_lone(xy, da))
                    add(name, "clumps_on_lines_%s" % tag, nc, 0, nc == 0)
                    add(name, "rows_along_lines_%s" % tag, nr, 0, nr == 0)
                    add(name, "lone_specks_%s" % tag, nl, 0, nl == 0)
    if len(tan_near_vals) == 2:
        v = list(tan_near_vals.values())
        r = abs(v[0] - v[1]) / max(min(v), 1e-6)
        add("view", "tan_near_left_right_diff", r, A["butt_pair_tan_near_ratio"], r <= A["butt_pair_tan_near_ratio"])
    if "layer" in res:
        n_iso = isolated_specks(res["layer"], masks["vis_bare"] if masks is not None else None)
        add("view", "isolated_one_pixel_specks", n_iso, 0, n_iso == 0)
    if clothed_in is not None and bare_in is not None:
        H, W = bare_in.shape[:2]
        allowed = np.zeros((H, W), bool)
        for poly in view.get("erase", []):
            allowed |= poly_mask((H, W), poly)
        for a in view["areas"].values():
            allowed |= area_masks(a, (H, W))[0]
        prot = protect_mask(view, (H, W))
        for nm, before, after in (("clothed", clothed_in, res["clothed"]), ("bare", bare_in, res["bare"])):
            ch = np.abs(before[..., :3].astype(int) - after[..., :3].astype(int)).max(-1) > 0
            add("view", "changed_px_outside_areas_" + nm, int((ch & ~allowed).sum()), 0, not (ch & ~allowed).any())
            if prot.any():
                add("view", "changed_px_in_erase_protect_" + nm, int((ch & prot).sum()), 0, not (ch & prot).any())
        same0 = np.abs(clothed_in[..., :3].astype(int) - bare_in[..., :3].astype(int)).max(-1) == 0
        diff = np.abs(res["clothed"].astype(int) - res["bare"].astype(int)).max(-1) > 0
        add("view", "identical_before_differ_after_px", int((same0 & diff).sum()), 0, not (same0 & diff).any())
    return out


def apply_pair(clothed, bare, dots, masks=None, view=None, clear_px=None, tan_strength=None):
    """Render ONE freckle layer from the bare image's skin and lines, and multiply it into the bare
    image and into the clothed image wherever the clothed image shows that skin. Skin visible in both
    images therefore gets identical pixels; garments simply cover the rest (fit_to_clothing() makes
    sure no dot is cut by a garment edge). Returns dict(clothed, bare, kept_clothed, kept_bare,
    alpha_clothed, alpha_bare, layer)."""
    if masks is None:
        masks = view_masks(clothed, bare, view, view.get("exclude_visible") if view else None)
    logm, alpha, kept = render_layer(bare.shape, dots, masks["vis_bare"], masks["tan"], clear_px, tan_strength)
    vb, vc = masks["vis_bare"], masks["vis_clothed"]
    ob = apply_layer(bare, logm, vb)
    oc = apply_layer(clothed, logm, vc)
    kc = []
    for i in kept:
        m, x0, y0, foot = dot_footprint(dots[i])
        n, hit = _footprint_hits(foot, x0, y0, vc)
        if hit > 0:
            kc.append(i)
    return dict(clothed=oc, bare=ob, kept_clothed=np.array(kc, int), kept_bare=kept,
                alpha_clothed=alpha * vc, alpha_bare=alpha * vb, layer=(logm * vb[..., None]).astype(np.float32))


def save_layer(path, layer):
    """Save a freckle layer (log multiplier) compactly: only its bounding box, float32, compressed."""
    nz = np.nonzero(np.abs(layer).max(-1) > 0)
    if len(nz[0]) == 0:
        y0 = y1 = x0 = x1 = 0
    else:
        y0, y1, x0, x1 = nz[0].min(), nz[0].max() + 1, nz[1].min(), nz[1].max() + 1
    np.savez_compressed(path, layer=layer[y0:y1, x0:x1], box=np.array([y0, y1, x0, x1]),
                        shape=np.array(layer.shape))


def load_layer(path):
    z = np.load(path)
    L = np.zeros(tuple(z["shape"]), np.float32)
    y0, y1, x0, x1 = z["box"]
    L[y0:y1, x0:x1] = z["layer"]
    return L


