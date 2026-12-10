"""Recommended anchors: two-view triangulation where a side view shows the item (depth from the drawing, row and
column from the canon front), mirror symmetry for the far-side twin, proxy only where no side view helps.
Projects them into every view (plus 4 three-quarter yaws as guides), checks visibility against the proxy, and
writes ../anchors.json, ../error_table.csv, ../error_table.md.  NOT CANON."""
from anchors import *
import os

E = json.load(open(WORK + 'errors.json'))
PR = json.load(open(WORK + 'pairs_and_head_rows.json'))
PK = {p[0]: p for p in PICKS}


def zfrom(view, u):
    return (REG['czL'] - u) if view.startswith('hisleft') else (u - REG['czR'])


def depthmap(k, th):
    f = WORK + f'depth_{k}.npy'
    if os.path.exists(f):
        return np.load(f).astype(np.float32)
    D = render(th); np.save(f, D.astype(np.float16)); return D


DM = {'front': depthmap('front', 0), 'hisleft': depthmap('hisleft', 90), 'back': depthmap('back', 180),
      'hisright': depthmap('hisright', 270)}
for th in (45, 315):
    DM[f'yaw{th}'] = depthmap(f'yaw{th}', th)
YAW = {'front': 0, 'hisleft': 90, 'back': 180, 'hisright': 270, 'yaw45': 45, 'yaw315': 315}


def radial_normal(P):
    sol = [s for s in sols(P[1]) if s['kind'] in ('central', 'leg')]
    if not sol: return (0.0, 1.0)
    s = min(sol, key=lambda s: abs(P[0] - s['xc']))
    gx = (P[0] - s['xc']) / s['a'] ** 2; gz = (P[2] - s['zc']) / s['b'] ** 2
    n = np.hypot(gx, gz)
    return (gx / n, gz / n) if n > 0 else (0.0, 1.0)


DL, DR = DRAWN['hisleft'], DRAWN['hisright']
REC = {}  # name -> (P, provenance, info)
for name, u, v, mode, grp, note in PICKS:
    X = u - CXF
    if name == 'septum_ring':
        Z = (zfrom('hisleft', DL[name][0]) + zfrom('hisright', DR[name][0])) / 2; prov = 'front + mean of both profiles'
    elif name in ('brow_barbell_L', 'vampire_bite_L', 'helix_ball_L', 'mid_helix_hoop_L', 'lobe_hoop_L'):
        Z = zfrom('hisleft', DL[name][0]); prov = 'front + his-left (two-view)'
    elif name in ('vampire_bite_R', 'rim_hoop_R', 'lobe_hoop_R'):
        Z = zfrom('hisright', DR[name][0]); prov = 'front + his-right (two-view)'
    elif name in ('nipple_L', 'nipple_R'):
        Z = (zfrom('hisleft', DL['nipple_L'][0]) + zfrom('hisright', DR['nipple_R'][0])) / 2
        prov = 'front pick (estimate) + mean chest-apex depth of both profiles'
    elif name == 'navel_skull':
        Z = lift(u, v, 'front')[2]
        prov = 'front + proxy front lift (agrees with his-left within 1 px; the his-right charm is an open defect, so it is not averaged in)'
    else:
        P = lift(u, v, mode); Z = P[2]; prov = f'front + proxy ({mode} lift)' + ('; side views not used (arm/leg pose differs between views)' if grp == 'limb' else '; profiles disagree on the neck row, so only the proxy is used')
    P = [float(X), float(v), float(Z)]
    info = LIFT_INFO.get((u, v, mode, ('hisleft', 'hisright')), dict(n=(0.0, 1.0), r=0.0)) if mode == 'axis' else dict(n=radial_normal(P), r=0.0)
    if mode == 'axis':
        lift(u, v, mode); info = LIFT_INFO[(u, v, mode, ('hisleft', 'hisright'))]
    REC[name] = (P, prov, info)

anchors = {}
rows = []
def main():
  for name, u, v, mode, grp, note in PICKS:
      P, prov, info = REC[name]
      P0 = lift(u, v, mode)
      a = dict(group=grp, note=note, pick_front=[u, v], P=[round(c, 1) for c in P], provenance=prov,
               P_front_lift_only=[round(c, 1) for c in P0], views={})
      for vk, th in YAW.items():
          pu, pv, dep = project(P, th)
          vis = visible(P, th, DM[vk], info)
          ent = dict(pred=[round(pu, 1), round(pv, 1)], visible=vis)
          dr = DRAWN.get(vk, {}).get(name)
          if dr is not None:
              ent['drawn'] = dr
              if dr != 'hidden':
                  ent['d'] = [None if dr[0] is None else round(dr[0] - pu, 1), round(dr[1] - pv, 1)]
          if vk.startswith('yaw'): ent['note'] = 'guide only: no drawing exists at this angle'
          a['views'][vk] = ent
          if vk in ('hisleft', 'hisright', 'back'):
              r0 = next((r for r in E['main'] if r['anchor'] == name and r['view'] == vk), {})
              rec = dict(anchor=name, view=vk, provenance=prov,
                         frontlift_pred=f"({r0.get('pred_u')}, {r0.get('pred_v')})", frontlift_du=r0.get('du'),
                         rec_pred=f'({round(pu, 1)}, {round(pv, 1)})', rec_visible=vis)
              if dr == 'hidden':
                  rec.update(drawn='hidden', vis_ok=(not vis), frontlift_vis_ok=r0.get('vis_agree'))
              elif dr is None:
                  rec.update(drawn='n/a')
              else:
                  du = None if dr[0] is None else round(dr[0] - pu, 1)
                  fit = (vk == 'hisleft' and ('his-left' in prov or 'both profiles' in prov)) or \
                        (vk == 'hisright' and ('his-right' in prov or 'both profiles' in prov))
                  if fit and du is not None: du = f'{du} (fit)'
                  rec.update(drawn=f'({dr[0]}, {dr[1]})', rec_du=du, dv=round(dr[1] - pv, 1), vis_ok=vis,
                             frontlift_vis_ok=r0.get('vis_agree'))
              rows.append(rec)
      anchors[name] = a

  # choker ring and back-centre rows
  ring = choker_ring(529, 16)
  anchors['choker_ring'] = dict(group='neck', provenance='proxy neck at the front row 529 (canon), rising 16 px to the back (mean of the two profiles)',
                                points_XYZphi=[[round(c, 1) for c in p] for p in ring],
                                drawn_rows={'front_centre': {'front': 529, 'front_v2': 550, 'hisleft': 515, 'hisright': 493},
                                            'back_centre': {'back': 479.5, 'hisleft': 498.5, 'hisright': 478}})
  for vk in ('hisleft', 'hisright', 'back'):
      for which, phi, drawn in [('front centre', 0.0, {'hisleft': 515, 'hisright': 493}.get(vk)),
                                ('back centre', np.pi, {'hisleft': 498.5, 'hisright': 478, 'back': 479.5}.get(vk))]:
          if drawn is None: continue
          p = min(ring, key=lambda q: abs(q[3] - phi))
          pu, pv, _ = project(p[:3], YAW[vk])
          rows.append(dict(anchor=f'choker {which} (ring)', view=vk, provenance='proxy ring', rec_pred=f'({round(pu, 1)}, {round(pv, 1)})',
                           drawn=f'(-, {drawn})', dv=round(drawn - pv, 1), rec_visible=True, vis_ok=True))

  out = dict(status='NOT CANON - study prototype (route B, 3D proxy). Nipple positions are estimates picked on the clothed front.',
             units='px of the aligned 1664x2496 turnaround frames. Body frame: X = his left (+), Y = image row (down), Z = his front (+).',
             cameras='orthographic (assumption). yaw t: u = U0(t) + X cos t - Z sin t, v = Y. front t=0 U0=cxF; his-left t=90 U0=czL; back t=180 U0=cxB; his-right t=270 U0=czR; other yaws U0=832.',
             registration=REG, rows_policy='Y of every anchor = the canon front row. Side/back drawings that disagree are drift to fix, not anchor error.',
             anchors=anchors, mirror_pair_test=PR['mirror_pairs'], head_row_offsets=PR['head_rows'],
             visibility_rule='point pushed 6 px out along its surface normal (rings: the ring point facing the camera) must not be behind the proxy depth by more than 4 px')
  save_json(out, OUT + 'anchors.json')

  keys = ['anchor', 'view', 'provenance', 'drawn', 'frontlift_pred', 'frontlift_du', 'rec_pred', 'rec_du', 'dv', 'rec_visible', 'vis_ok', 'frontlift_vis_ok']
  with open(OUT + 'error_table.csv', 'w', newline='') as f:
      w = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore'); w.writeheader()
      for r in rows: w.writerow(r)
  md = ['# Error table (route B, 3D proxy) - NOT CANON study numbers', '',
        'px in the aligned 1664 x 2496 frames. `drawn` = where the current image draws the item (u, v).',
        '`frontlift` = anchor picked on the front and lifted onto the proxy surface (proxy only).',
        '`rec` = recommended anchor (front pick + depth from one profile, mirrored for the twin; proxy only for limbs). `(fit)` = that view supplied the depth, so du is ~0 by construction and is NOT a test; the tests are the back view, the mirror-pair table and the leave-one-out table.',
        '`du` = drawn u - predicted u (depth placement error). `dv` = drawn row - canon front row (the drawings\' row drift; same for both anchors).',
        '`vis_ok` = proxy visibility agrees with the drawing (recommended anchor); `frontlift_vis_ok` = same for the front-only lift.', '',
        '| anchor | view | drawn | frontlift pred | frontlift du | rec pred | rec du | dv | rec visible | vis ok | frontlift vis ok | rec provenance |',
        '|---|---|---|---|---|---|---|---|---|---|---|---|']
  for r in rows:
      md.append('| ' + ' | '.join(str(r.get(k, '')) if r.get(k, '') is not None else '' for k in
                                  ['anchor', 'view', 'drawn', 'frontlift_pred', 'frontlift_du', 'rec_pred', 'rec_du', 'dv', 'rec_visible', 'vis_ok', 'frontlift_vis_ok', 'provenance']) + ' |')
  md += ['', '## Mirror-pair test (depth from one profile predicts the twin in the other profile)', '',
         '| source (view) | target (view) | Z source | pred u | drawn u | du | drawn row - front row |', '|---|---|---|---|---|---|---|']
  for p in PR['mirror_pairs']:
      md.append(f"| {p['source']} | {p['target']} | {p['Z_source']} | {p['pred_u']} | {p['drawn_u']} | {p['du']} | {p['dv']} |")
  md += ['', '## Head rows: per-view rigid offset of the head items vs the canon front', '',
         '| view | median dv (px) | max residual after removing it (px) |', '|---|---|---|']
  for k, v in PR['head_rows'].items():
      md.append(f"| {k} | {v['median_offset']} | {v['max_abs_residual']} |")
  md += ['', '## Leave-one-profile-out (proxy built without the view it predicts; front-only lift)', '',
         '| anchor | view | built from | pred | drawn | du | dv | visible pred | vis ok |', '|---|---|---|---|---|---|---|---|---|']
  for r in E['leave_one_side_out']:
      md.append(f"| {r['anchor']} | {r['view']} | {r['built_from']} | ({r.get('pred_u','')}, {r.get('pred_v','')}) | "
                f"{r.get('drawn') or (r.get('drawn_u'), r.get('drawn_v'))} | {r.get('du','')} | {r.get('dv','')} | {r['visible_pred']} | {r.get('vis_agree')} |")
  open(OUT + 'error_table.md', 'w').write('\n'.join(md) + '\n')
  for r in rows:
      print({k: r.get(k) for k in ['anchor', 'view', 'drawn', 'frontlift_du', 'rec_pred', 'rec_du', 'dv', 'rec_visible', 'vis_ok', 'frontlift_vis_ok']})


if __name__ == '__main__':
    main()
