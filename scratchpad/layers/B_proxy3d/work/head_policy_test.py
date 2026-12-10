"""Visibility of the head anchors with the strict 4-view hull vs an 'authority' head (front width + his-left depth)."""
import hull
from final_anchors import *
res = {}
for pol in ('strict', 'authority'):
    hull.HEAD_POLICY = pol; SOLS.clear()
    res[pol] = {}
    for vk, th in (('hisleft', 90), ('hisright', 270), ('back', 180), ('front', 0)):
        D = render(th, rows=range(250, 560))
        for name in ['septum_ring', 'brow_barbell_L', 'vampire_bite_R', 'vampire_bite_L', 'helix_ball_L', 'mid_helix_hoop_L',
                     'lobe_hoop_L', 'rim_hoop_R', 'lobe_hoop_R']:
            P = REC[name][0]
            vis = visible(P, th, D, dict(n=radial_normal(P), r=0.0))
            dr = DRAWN.get(vk, {}).get(name)
            truth = True if vk == 'front' else (None if dr is None else dr != 'hidden')
            res[pol][f'{name}@{vk}'] = dict(pred=vis, drawn_visible=truth, ok=(None if truth is None else vis == truth))
    n_ok = sum(1 for v in res[pol].values() if v['ok']); n = sum(1 for v in res[pol].values() if v['ok'] is not None)
    res[pol]['_summary'] = f'{n_ok}/{n} agree'
    print(pol, res[pol]['_summary'], [k for k, v in res[pol].items() if k != '_summary' and v['ok'] is False])
hull.HEAD_POLICY = 'strict'
save_json(res, WORK + 'head_policy_visibility.json')
