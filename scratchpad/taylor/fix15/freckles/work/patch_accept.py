p = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/freckles14.py'
s = open(p).read()

# 1) drawn-dot stats in apply_view ------------------------------------------------------------------
old = """    # which dots survived in each image (indices into allD)
    off = 0
    for name in view["areas"]:
        n = len(dts[name])
        kb = res["kept_bare"]
        kc = res["kept_clothed"]
        st[name]["drawn_bare"] = int(((kb >= off) & (kb < off + n)).sum())
        st[name]["drawn_clothed"] = int(((kc >= off) & (kc < off + n)).sum())
        off += n
"""
new = """    # which dots survived in each image (indices into allD); line checks on the dots actually drawn
    off = 0
    regs, lns = view_regions(view, shape), view_lines(view)
    tan = masks["tan"]
    for name in view["areas"]:
        n = len(dts[name])
        kb = res["kept_bare"]
        kc = res["kept_clothed"]
        st[name]["drawn_bare"] = int(((kb >= off) & (kb < off + n)).sum())
        st[name]["drawn_clothed"] = int(((kc >= off) & (kc < off + n)).sum())
        loc = (kb[(kb >= off) & (kb < off + n)] - off).astype(int)
        rg = {k.split(":", 1)[1] if ":" in k else "support": m for k, m in regs.items() if k.split(":")[0] == name}
        ln = {k.split(":", 1)[1]: v for k, v in lns.items() if k.split(":")[0] == name}
        sd = stats(dts[name], rg, ln, kept=loc)
        st[name]["drawn_bare_lines"] = {k: dict(within3=v["within3"], within6=v["within6"],
                                                hugging_ratio=v["hugging_ratio"]) for k, v in sd["lines"].items()}
        if len(loc):
            D = dts[name][loc]
            ti = tan[np.clip(D[:, 1].astype(int), 0, shape[0] - 1), np.clip(D[:, 0].astype(int), 0, shape[1] - 1)]
            st[name]["drawn_bare_on_tan"] = int((ti > 0.5).sum())
        else:
            st[name]["drawn_bare_on_tan"] = 0
        off += n
"""
assert old in s
s = s.replace(old, new)

# 2) acceptance checks ---------------------------------------------------------------------------------
accept = '''

# acceptance thresholds (README "Acceptance checks"); visible numbers are the 1x detector's
ACCEPT = dict(
    butt_crescent_mean=(24.0, 45.0),      # clothed crescent, visible dots / 50x50 (comic 25-37)
    butt_crescent_winmax=60.0,            # densest 50x50 window in the clothed crescent
    butt_upper_mean=(1.0, 12.0),          # bare, top of the buttock (target sprinkle 3-8)
    dot_d_median=(1.8, 2.8),              # visible half-max diameter px (comic 1.95-2.26)
    contrast_median=(18.0, 50.0),         # visible peak luminance drop on pale skin (comic 27-32)
    clark_evans=(0.6, 1.2),               # dot list, whole area: clumped .. random, never even/grid
    touching_share=(0.08, 0.45),          # dense crescent: many touching / in small clumps
    hugging_max=1.8,                      # drawn dots within 6 px of a hem/tan/outline/sleeve line
    stencil_max=0.85,                     # density iso-lines vs hem/tan/sleeve line (1 = parallel)
    butt_on_tan_min=5,                    # the field carries onto the tan below the crescent
    shoulder_mean_max=12.0,               # light dusting (bare, visible / 50x50)
    shoulder_winmax=25.0,
    shoulder_drawn_min=6,
    shoulder_on_tan_min=1,                # carries across the sleeve tan line
)


def acceptance(view, res, clothed_in=None, bare_in=None):
    """Pass/fail list for one apply_view() result. Each item: dict(area, check, value, limit, ok).
    With the input images, also checks that nothing changed outside the erase polygons and the
    freckle supports (the face and every other part of the art stay byte-identical)."""
    A = ACCEPT
    out = []

    def add(area, check, value, limit, ok):
        out.append(dict(area=area, check=check, value=None if value is None else round(float(value), 3),
                        limit=limit, ok=bool(ok)))

    def rng(area, check, v, lim):
        add(area, check, v, list(lim), v is not None and lim[0] <= v <= lim[1])

    st = res["stats"]
    for name, a in view["areas"].items():
        s1 = st[name]
        vis = s1.get("visible_1x", {})
        kind = a.get("kind", "butt")
        lines_d = s1.get("drawn_bare_lines", {})
        for ln, v in lines_d.items():
            if ln in ("cleft", "fold"):
                continue
            h = v["hugging_ratio"]
            if h is not None and v["within6"] >= 3:
                add(name, "hugging_ratio_drawn:" + ln, h, A["hugging_max"], h <= A["hugging_max"])
        for ln, v in s1.get("lines", {}).items():
            if ln in ("hem", "tan_line", "sleeve_line") and v.get("stencil_field") is not None:
                add(name, "stencil_field:" + ln, v["stencil_field"], A["stencil_max"],
                    v["stencil_field"] <= A["stencil_max"])
            if ln == "fold":
                add(name, "dots_within_3px_of_fold", v["within3"], 0, v["within3"] == 0)
        ce = s1["regions"].get("support", {}).get("clark_evans")
        rng(name, "clark_evans_support", ce, A["clark_evans"])
        if kind == "butt":
            c = vis.get("clothed", {}).get("crescent")
            if c:
                rng(name, "visible_crescent_clothed_mean_per50", c["mean_per50"], A["butt_crescent_mean"])
                if c["win_max"]:
                    add(name, "visible_crescent_clothed_win_max", c["win_max"], A["butt_crescent_winmax"],
                        c["win_max"] <= A["butt_crescent_winmax"])
            cb = vis.get("bare", {}).get("crescent")
            if cb:
                rng(name, "visible_crescent_bare_d_median", cb["d_median"], A["dot_d_median"])
                rng(name, "visible_crescent_bare_contrast_median", cb["contrast_median"], A["contrast_median"])
            u = vis.get("bare", {}).get("upper")
            if u:
                rng(name, "visible_upper_bare_mean_per50", u["mean_per50"], A["butt_upper_mean"])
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
    if clothed_in is not None and bare_in is not None:
        H, W = bare_in.shape[:2]
        allowed = np.zeros((H, W), bool)
        for poly in view.get("erase", []):
            allowed |= poly_mask((H, W), poly)
        for a in view["areas"].values():
            allowed |= area_masks(a, (H, W))[0]
        for nm, before, after in (("clothed", clothed_in, res["clothed"]), ("bare", bare_in, res["bare"])):
            ch = np.abs(before[..., :3].astype(int) - after[..., :3].astype(int)).max(-1) > 0
            add("view", "changed_px_outside_areas_" + nm, int((ch & ~allowed).sum()), 0, not (ch & ~allowed).any())
    return out
'''
anchor = "\ndef apply_pair(clothed, bare, dots"
assert anchor in s
s = s.replace(anchor, accept + "\n" + anchor, 1)

# 3) CLI stats: dots json is {area: [dot, ...]} -----------------------------------------------------------
old = """        with open(args.dots) as f:
            dots = dots_from_json(json.load(f))
        print(json.dumps(view_stats(view, dots), indent=1))"""
new = """        with open(args.dots) as f:
            j = json.load(f)
        if isinstance(j, list):                       # a bare list: treat as the view's only area
            j = {next(iter(view["areas"])): j}
        dots = {k: dots_from_json(v) for k, v in j.items()}
        dens = {k: area_density(view["areas"][k], tuple(view["shape"])) for k in dots}
        print(json.dumps(view_stats(view, dots, dens), indent=1))"""
assert old in s
s = s.replace(old, new)

# 4) CLI apply: acceptance output ---------------------------------------------------------------------
old = """    if args.cmd == "apply":
        view = load_view(args.view)
        res = apply_view(view, load_rgb(args.clothed), load_rgb(args.bare), erase=not args.no_erase,
                         maps_dir=args.maps)"""
new = """    if args.cmd == "apply":
        view = load_view(args.view)
        cin, bin_ = load_rgb(args.clothed), load_rgb(args.bare)
        res = apply_view(view, cin, bin_, erase=not args.no_erase, maps_dir=args.maps)
        res["stats"]["acceptance"] = acceptance(view, res, cin, bin_)
        bad = [c for c in res["stats"]["acceptance"] if not c["ok"]]
        print("acceptance: %d checks, %d failed" % (len(res["stats"]["acceptance"]), len(bad)))
        for c in bad:
            print("  FAIL", c)"""
assert old in s
s = s.replace(old, new)
open(p, 'w').write(s)
print('ok')
