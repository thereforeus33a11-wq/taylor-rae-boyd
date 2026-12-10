"""Place 3D anchors by picking on the canon front and lifting onto the proxy; project into the other views and
compare with where the drawings actually put each item.  Writes <TAYLOR_PROXY_WORK>/anchors.json and error_table.{md,csv}."""
from render import *
import csv

CXF = REG['cxF']

# ---------------------------------------------------------------- picks on the canon front (old face) ------------
# (name, u, v, lift mode, group, note). Centres from venice_help/piercing_detail/PIERCING_STYLE.md where given.
PICKS = [
    ('septum_ring', 838, 434, 'front', 'face', 'ring centre'),
    ('brow_barbell_L', 920.5, 319, 'front', 'face', 'between the 2 balls (312/326)'),
    ('vampire_bite_R', 823, 472, 'front', 'face', 'his right stud (image-left)'),
    ('vampire_bite_L', 857, 469, 'front', 'face', 'his left stud (image-right)'),
    ('helix_ball_L', 1001, 361, 'front', 'ear', 'his left upper helix, black ball'),
    ('mid_helix_hoop_L', 996, 387, 'front', 'ear', 'his left mid-helix hoop'),
    ('lobe_hoop_L', 960, 429, 'front', 'ear', 'his left lobe hoop (ring centre)'),
    ('rim_hoop_R', 693, 412, 'front', 'ear', 'his right rim hoop'),
    ('lobe_hoop_R', 732, 449, 'front', 'ear', 'his right lobe hoop (ring centre)'),
    ('choker_front_centre', 849, 529, 'front', 'neck', 'band centre row at the throat (top 519, bottom 539)'),
    ('nipple_R', 765, 744, 'profile', 'chest', 'ESTIMATE: centre of his right chest mound (not visible in clothed canon)'),
    ('nipple_L', 920, 744, 'profile', 'chest', 'ESTIMATE: centre of his left chest mound (not visible in clothed canon)'),
    ('navel_skull', 837, 984, 'front', 'body', 'skull charm centre'),
    ('glove_cuff_R', 401, 1097, 'axis', 'limb', 'top edge of his right glove cuff, wrist axis'),
    ('glove_cuff_L', 1266, 1097, 'axis', 'limb', 'top edge of his left glove cuff, wrist axis'),
    ('boot_collar_R', 634, 2002, 'axis', 'limb', 'his right boot collar top, leg axis'),
    ('boot_collar_L', 1029.5, 2002, 'axis', 'limb', 'his left boot collar top, leg axis'),
]
# v2 front picks = canon picks moved by the shifts measured in layers/audit/work/measurements.json
V2_SHIFT = {'septum_ring': (0, -3), 'brow_barbell_L': (-1, 4), 'vampire_bite_R': (-1.9, -2.3), 'vampire_bite_L': (1.5, -2.5),
            'helix_ball_L': (-2, -5), 'mid_helix_hoop_L': (-2, -5), 'lobe_hoop_L': (-2, -5), 'rim_hoop_R': (2, -2),
            'lobe_hoop_R': (1, -4), 'choker_front_centre': (0, 21)}

# ---------------------------------------------------------------- where the other views draw them ---------------
# (u, v) measured (audit measurements.json + my own crops in work/verify_*.png); 'hidden' = correctly not visible;
# None = not measured / not applicable.
DRAWN = {
    'hisleft': {
        'septum_ring': (687, 425.5), 'brow_barbell_L': (756.7, 302.4), 'vampire_bite_L': (706.8, 468.0),
        'vampire_bite_R': 'hidden', 'helix_ball_L': (925, 341), 'mid_helix_hoop_L': (919, 372),
        'lobe_hoop_L': (872.5, 420.5), 'rim_hoop_R': 'hidden', 'lobe_hoop_R': 'hidden',
        'choker_front_centre': (None, 515), 'navel_skull': (680, 1000), 'glove_cuff_L': (902, 1218),
        'glove_cuff_R': 'hidden', 'boot_collar_L': (888.5, 2020), 'nipple_L': (629, 750),
    },
    'hisright': {
        'septum_ring': (969.5, 405.5), 'vampire_bite_R': (944.1, 445.7), 'vampire_bite_L': 'hidden',
        'brow_barbell_L': 'hidden', 'rim_hoop_R': (740, 372), 'lobe_hoop_R': (782.5, 399),
        'helix_ball_L': 'hidden', 'mid_helix_hoop_L': 'hidden', 'lobe_hoop_L': 'hidden',
        'choker_front_centre': (None, 493), 'navel_skull': (960, 976), 'glove_cuff_R': (779, 1103),
        'glove_cuff_L': 'hidden', 'boot_collar_R': (760.5, 2028), 'nipple_R': (1017, 715),
    },
    'back': {
        'helix_ball_L': (700, 309), 'mid_helix_hoop_L': (700, 337), 'lobe_hoop_L': (726, 375.5),
        'rim_hoop_R': (969.5, 392), 'lobe_hoop_R': (938, 415.5), 'septum_ring': 'hidden', 'vampire_bite_R': 'hidden',
        'vampire_bite_L': 'hidden', 'brow_barbell_L': 'hidden', 'navel_skull': 'hidden', 'nipple_R': 'hidden',
        'nipple_L': 'hidden', 'glove_cuff_L': (408, 1107), 'glove_cuff_R': (1237, 1105),
        'boot_collar_L': (632, 2017), 'boot_collar_R': (1022.5, 2017),
    },
    'hisleft_v2': {'septum_ring': (685, 420.5), 'brow_barbell_L': (759.7, 303.7), 'vampire_bite_L': (706.2, 458.2),
                   'helix_ball_L': (925, 341), 'mid_helix_hoop_L': (919, 372), 'lobe_hoop_L': (872.5, 420.5)},
    'hisright_v2': {'septum_ring': (965.5, 400.5), 'vampire_bite_R': (935.2, 437.2),
                    'rim_hoop_R': (740, 372), 'lobe_hoop_R': (782.5, 399)},
}
CHOKER_BACK_DRAWN = {'back': (None, 479.5), 'hisleft': (None, 498.5), 'hisright': (None, 478)}
SOLS = {}


def sols(y, zviews=('hisleft', 'hisright'), xviews=('front', 'back')):
    key = (int(round(y)), zviews, xviews)
    if key not in SOLS:
        SOLS[key] = row_solids(int(round(y)), xviews, zviews)[0]
    return SOLS[key]


LIFT_INFO = {}


def lift(u, v, mode, zviews=('hisleft', 'hisright'), xviews=('front', 'back')):
    """Returns [X, Y, Z]; LIFT_INFO[(u, v, mode, zviews)] keeps the outward normal (nx, nz) and limb radius."""
    X = u - CXF; Y = v
    sol = sols(Y, zviews, xviews)
    n = (0.0, 1.0); r = 0.0
    Z = None
    if mode == 'front':
        Z = front_surface_Z(sol, X)
        if Z is not None:
            s = max((s for s in sol if abs((X - s['xc']) / s['a']) <= 1),
                    key=lambda s: s['zc'] + s['b'] * (1 - abs((X - s['xc']) / s['a']) ** s['p']) ** (1 / s['p']))
            gx = s['p'] * np.sign(X - s['xc']) * abs((X - s['xc']) / s['a']) ** (s['p'] - 1) / s['a']
            gz = s['p'] * np.sign(Z - s['zc']) * abs((Z - s['zc']) / s['b']) ** (s['p'] - 1) / s['b']
            nn = np.hypot(gx, gz); n = (gx / nn, gz / nn)
    elif mode == 'profile':
        Z = max(s['zc'] + s['b'] for s in sol if s['kind'] == 'central')
    elif mode == 'axis':
        cand = [s for s in sol if s['X'][0] - 2 <= X <= s['X'][1] + 2]
        if cand:
            Z = cand[0]['zc']; r = min(cand[0]['a'], cand[0]['b'])
    if Z is None:  # ray misses the carved proxy (views disagree here): use nearest solid centre
        s = min(sol, key=lambda s: abs(X - s['xc']))
        Z = s['zc']
    LIFT_INFO[(u, v, mode, zviews)] = dict(n=n, r=r)
    return [float(X), float(Y), float(Z)]


def visible(P, th, D, info=None, tol=4, out=6):
    """Surface items: test the point pushed `out` px along its outward normal (piercings stand off the skin);
    items on the outline then count as visible. Rings around a limb (r>0): test the ring point facing the camera."""
    info = info or dict(n=(0.0, 1.0), r=0.0)
    t = np.radians(th)
    d = (np.sin(t), np.cos(t))
    X, Y, Z = P
    if info['r'] > 0:
        Q = (X + info['r'] * d[0], Y, Z + info['r'] * d[1])
    else:
        Q = (X + out * info['n'][0], Y, Z + out * info['n'][1])
    u, v, dep = project(Q, th)
    ui, vi = int(round(u)), int(round(v))
    if not (0 <= ui < W and 0 <= vi < H): return False
    win = D[max(0, vi - 1):vi + 2, max(0, ui - 1):ui + 2].astype(np.float32)
    win = win[np.isfinite(win)]
    if win.size == 0: return True
    return bool(dep >= win.max() - tol)


def choker_ring(y_front, rise_back, zviews=('hisleft', 'hisright')):
    """Points on the proxy neck at the choker: row varies from y_front (front) to y_front - rise_back (back)."""
    pts = []
    for phi in np.linspace(0, 2 * np.pi, 73)[:-1]:
        y = y_front - rise_back * (1 - np.cos(phi)) / 2
        sol = [s for s in sols(y, zviews) if s['kind'] == 'central']
        if not sol: continue
        s = sol[0]
        X = s['xc'] + s['a'] * np.sin(phi); Z = s['zc'] + s['b'] * np.cos(phi)
        pts.append([float(X), float(y), float(Z), float(phi)])
    return pts


if __name__ == '__main__':
    views = {'hisleft': 90, 'hisright': 270, 'back': 180}
    depth = {k: render(th) for k, th in views.items()}
    depth['front'] = render(0)
    anchors = {}
    rows = []
    for name, u, v, mode, grp, note in PICKS:
        P = lift(u, v, mode)
        a = dict(group=grp, note=note, pick_front=[u, v], lift=mode, P=[round(c, 1) for c in P], views={})
        for vk, th in list(views.items()) + [('front', 0)]:
            pu, pv, dep = project(P, th)
            vis = visible(P, th, depth[vk], LIFT_INFO[(u, v, mode, ('hisleft', 'hisright'))])
            a['views'][vk] = dict(pred=[round(pu, 1), round(pv, 1)], visible_pred=vis)
            if vk == 'front': continue
            dr = DRAWN.get(vk, {}).get(name)
            rec = dict(anchor=name, group=grp, view=vk, pred_u=round(pu, 1), pred_v=round(pv, 1), visible_pred=vis)
            if dr == 'hidden':
                rec.update(drawn='hidden', vis_agree=(not vis))
            elif dr is None:
                rec.update(drawn='n/a')
            else:
                du = None if dr[0] is None else round(dr[0] - pu, 1)
                dv = round(dr[1] - pv, 1)
                rec.update(drawn_u=dr[0], drawn_v=dr[1], du=du, dv=dv,
                           err=round(float(np.hypot(du or 0, dv)), 1), vis_agree=vis)
            a['views'][vk]['drawn'] = dr
            rows.append(rec)
        for th in (45, 135, 225, 315):
            pu, pv, dep = project(P, th)
            a['views'][f'yaw{th}'] = dict(pred=[round(pu, 1), round(pv, 1)], note='guide only, no drawing exists')
        anchors[name] = a

    # -------- choker ring: front row from the front view, rise to the back from the side views (avg 16 px)
    ring = choker_ring(529, 16)
    back_pt = min(ring, key=lambda p: abs(p[3] - np.pi))
    for vk, th in views.items():
        pu, pv, _ = project(back_pt[:3], th)
        dr = CHOKER_BACK_DRAWN[vk]
        rows.append(dict(anchor='choker_back_centre (ring model, rise 16)', group='neck', view=vk, pred_u=round(pu, 1),
                         pred_v=round(pv, 1), visible_pred=(vk != 'front'), drawn_u=None, drawn_v=dr[1], du=None,
                         dv=round(dr[1] - pv, 1), err=round(abs(dr[1] - pv), 1), vis_agree=True))
    anchors['choker_ring'] = dict(group='neck', note='ring on the proxy neck; front row 529 from the front view, rises 16 px to the back (mean of the two side views)',
                                  points_XYZphi=[[round(c, 1) for c in p] for p in ring])

    # -------- triangulated ear anchors: X,Y from the front, Z from the side view that shows that ear
    tri = {}
    for name, side, sgn in [('helix_ball_L', 'hisleft', -1), ('mid_helix_hoop_L', 'hisleft', -1), ('lobe_hoop_L', 'hisleft', -1),
                            ('rim_hoop_R', 'hisright', 1), ('lobe_hoop_R', 'hisright', 1)]:
        u, v = [p for p in PICKS if p[0] == name][0][1:3]
        du_side = DRAWN[side][name]
        Z = (REG['czL'] - du_side[0]) if side == 'hisleft' else (du_side[0] - REG['czR'])
        P = [u - CXF, v, Z]
        pu, pv, _ = project(P, 180)
        dr = DRAWN['back'][name]
        tri[name] = dict(P=[round(c, 1) for c in P], from_views=['front', side], back_pred=[round(pu, 1), round(pv, 1)],
                         back_drawn=dr, du=round(dr[0] - pu, 1), dv=round(dr[1] - pv, 1),
                         row_disagreement_front_vs_side=round(du_side[1] - v, 1))
        rows.append(dict(anchor=name + ' (triangulated front+' + side + ')', group='ear', view='back', pred_u=round(pu, 1),
                         pred_v=round(pv, 1), visible_pred=True, drawn_u=dr[0], drawn_v=dr[1], du=round(dr[0] - pu, 1),
                         dv=round(dr[1] - pv, 1), err=round(float(np.hypot(dr[0] - pu, dr[1] - pv)), 1), vis_agree=True))
    # -------- v2 face set: v2 front picks -> v2 side views
    for name, u, v, mode, grp, note in PICKS:
        if name not in V2_SHIFT: continue
        sh = V2_SHIFT[name]
        P = lift(u + sh[0], v + sh[1], mode)
        for vk, th in [('hisleft_v2', 90), ('hisright_v2', 270)]:
            dr = DRAWN[vk].get(name)
            if dr is None or dr == 'hidden': continue
            pu, pv, _ = project(P, th)
            rows.append(dict(anchor=name, group=grp + ' (v2)', view=vk, pred_u=round(pu, 1), pred_v=round(pv, 1),
                             visible_pred=True, drawn_u=dr[0], drawn_v=dr[1], du=round(dr[0] - pu, 1),
                             dv=round(dr[1] - pv, 1), err=round(float(np.hypot(dr[0] - pu, dr[1] - pv)), 1), vis_agree=True))

    # -------- leave-one-side-out: proxy without view k predicts view k
    loo = []
    for held, th, keep in [('hisright', 270, ('hisleft',)), ('hisleft', 90, ('hisright',))]:
        Dh = render(th, zviews=keep)
        for name, u, v, mode, grp, note in PICKS:
            dr = DRAWN[held].get(name)
            if dr is None: continue
            P = lift(u, v, mode, zviews=keep)
            pu, pv, dep = project(P, th)
            vis = visible(P, th, Dh, LIFT_INFO[(u, v, mode, keep)])
            if dr == 'hidden':
                loo.append(dict(anchor=name, view=held, built_from='front+back+' + keep[0], drawn='hidden', visible_pred=vis, vis_agree=not vis))
            else:
                du = None if dr[0] is None else round(dr[0] - pu, 1)
                loo.append(dict(anchor=name, view=held, built_from='front+back+' + keep[0], pred_u=round(pu, 1), pred_v=round(pv, 1),
                                drawn_u=dr[0], drawn_v=dr[1], du=du, dv=round(dr[1] - pv, 1),
                                err=round(float(np.hypot(du or 0, dr[1] - pv)), 1), visible_pred=vis, vis_agree=vis))
    # -------- mirror-pair test: triangulate item A (front + the side that shows it), predict partner B in the
    # other side view using symmetry in depth (Z_B = Z_A) and B's own front pick for X and row.
    pairs = []
    PK = {p[0]: p for p in PICKS}
    for a_name, a_side, b_name, b_side in [('lobe_hoop_L', 'hisleft', 'lobe_hoop_R', 'hisright'),
                                           ('lobe_hoop_R', 'hisright', 'lobe_hoop_L', 'hisleft'),
                                           ('vampire_bite_L', 'hisleft', 'vampire_bite_R', 'hisright'),
                                           ('vampire_bite_R', 'hisright', 'vampire_bite_L', 'hisleft'),
                                           ('nipple_L', 'hisleft', 'nipple_R', 'hisright'),
                                           ('nipple_R', 'hisright', 'nipple_L', 'hisleft'),
                                           ('glove_cuff_L', 'hisleft', 'glove_cuff_R', 'hisright'),
                                           ('glove_cuff_R', 'hisright', 'glove_cuff_L', 'hisleft'),
                                           ('mid_helix_hoop_L', 'hisleft', 'rim_hoop_R', 'hisright'),
                                           ('rim_hoop_R', 'hisright', 'mid_helix_hoop_L', 'hisleft')]:
        da = DRAWN[a_side][a_name]; db = DRAWN[b_side][b_name]
        Za = (REG['czL'] - da[0]) if a_side == 'hisleft' else (da[0] - REG['czR'])
        Xb = PK[b_name][1] - CXF; Yb = PK[b_name][2]
        pu, pv, _ = project([Xb, Yb, Za], VIEW_YAW[b_side])
        pairs.append(dict(source=f'{a_name} ({a_side})', target=f'{b_name} ({b_side})', Z_source=round(Za, 1),
                          pred_u=round(pu, 1), drawn_u=db[0], du=round(db[0] - pu, 1),
                          pred_v_front_row=Yb, drawn_v=db[1], dv=round(db[1] - Yb, 1),
                          dv_vs_source_view_row=round(db[1] - da[1], 1)))
    # -------- head rows: per-view rigid vertical offset of the head items, and what is left after removing it
    head_items = ['septum_ring', 'brow_barbell_L', 'vampire_bite_R', 'vampire_bite_L', 'helix_ball_L', 'mid_helix_hoop_L',
                  'lobe_hoop_L', 'rim_hoop_R', 'lobe_hoop_R']
    head_rows = {}
    for vk in ['hisleft', 'hisright', 'back', 'hisleft_v2', 'hisright_v2']:
        dvs = {r['anchor']: r['dv'] for r in rows if r['view'] == vk and r['anchor'] in head_items and r.get('dv') is not None}
        if not dvs: continue
        med = float(np.median(list(dvs.values())))
        head_rows[vk] = dict(dv_per_item=dvs, median_offset=round(med, 1),
                             residual_after_offset={k: round(v - med, 1) for k, v in dvs.items()},
                             max_abs_residual=round(max(abs(v - med) for v in dvs.values()), 1))
    save_json(dict(mirror_pairs=pairs, head_rows=head_rows), WORK + 'pairs_and_head_rows.json')
    print('--- PAIRS')
    for p in pairs: print(p)
    print('--- HEAD ROWS')
    print(json.dumps(head_rows, indent=1))
    out = dict(units='px of the aligned 1664x2496 turnaround frames; body frame X = his left +, Y = image row, Z = his front +',
               cameras='orthographic; front u=cxF+X, back u=cxB-X, hisleft u=czL-Z, hisright u=czR+Z; yaw t: u=U0+X cos t - Z sin t',
               registration=REG, anchors=anchors, triangulated_ears=tri,
               status='study prototype (route B, 3D proxy). Nipple positions are estimates.')
    save_json(out, OUT + 'anchors.json')
    save_json(dict(main=rows, leave_one_side_out=loo), WORK + 'errors.json')
    with open(OUT + 'error_table.csv', 'w', newline='') as f:
        keys = ['anchor', 'group', 'view', 'pred_u', 'pred_v', 'drawn_u', 'drawn_v', 'drawn', 'du', 'dv', 'err', 'visible_pred', 'vis_agree']
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow(r)
    with open(WORK + 'loo_table.csv', 'w', newline='') as f:
        keys = ['anchor', 'view', 'built_from', 'pred_u', 'pred_v', 'drawn_u', 'drawn_v', 'drawn', 'du', 'dv', 'err', 'visible_pred', 'vis_agree']
        w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
        for r in loo: w.writerow(r)
    for r in rows:
        print({k: r.get(k) for k in ['anchor', 'view', 'pred_u', 'pred_v', 'drawn_u', 'drawn_v', 'drawn', 'du', 'dv', 'err', 'visible_pred', 'vis_agree']})
    print('--- LOO')
    for r in loo:
        print({k: r.get(k) for k in ['anchor', 'view', 'pred_u', 'pred_v', 'drawn_u', 'drawn_v', 'drawn', 'du', 'dv', 'err', 'visible_pred', 'vis_agree']})
