import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
R = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism/masks'
v = sys.argv[1]
view = F.load_view(v)
c = F.load_rgb(FR + '/demo/in/%s_clothed.png' % v)
b = F.load_rgb(FR + '/demo/in/%s_bare.png' % v)
dots = json.load(open(FR + '/demo/%s_dots.json' % v))
res = F.apply_view15(view, c, b, dots=F.dots_from_json(dots))
m = res['masks']; dd = res['dd']
# verify same output as demo
demo_b = F.load_rgb(FR + '/demo/%s_bare_v15demo.png' % v)
print('bare identical to demo:', int((demo_b != res['bare']).any(-1).sum()))
out = {}
for k in ['zone','sil_dist','ink','tan_step','hem','vis_bare','vis_clothed','skin_b','fg','hair','nodot','e','occ_clothed','body_b','bg']:
    if k in m:
        out['m_'+k] = np.asarray(m[k])
for k in ['dens','scatter','patch','patch_share','d_den','d_tee','g_den','g_tee','fold']:
    out[k] = np.asarray(dd[k]) if not isinstance(dd[k], dict) else np.zeros(1)
parts = dd.get('parts', {})
for k in ['label','theta','seg']:
    if k in parts:
        out['p_'+k] = np.asarray(parts[k])
print('mask keys', list(m.keys()))
print('dd keys', list(dd.keys()))
print('parts keys', list(parts.keys()) if isinstance(parts, dict) else type(parts))
np.savez_compressed(R + '/%s_masks.npz' % v, **out)
json.dump([p.get('name', str(i)) for i, p in enumerate(view['parts'])], open(R + '/%s_partnames.json' % v, 'w'))
