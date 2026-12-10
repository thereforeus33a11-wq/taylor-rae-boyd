import sys, json, time
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F
v = sys.argv[1]; n = int(sys.argv[2])
view = F.load_view(v)
c = F.load_rgb('in2/%s_clothed.png' % v)[..., :3]; b = F.load_rgb('in2/%s_bare.png' % v)[..., :3]
m = F.view_masks15(c, b, view)
for k in range(n):
    t0 = time.time()
    res = F.apply_view15(view, c, b, masks=m, seed_offset=k)
    st = F.stats15(view, res, detect=False)
    acc = F.acceptance15(view, res, st)
    bad = [(x['name'], x['value']) for x in acc if not x['ok']]
    hb = [x['value'] for x in acc if x['name'] == 'clothed_hem_band']
    print(v, k, 'hem', hb, 'bad', bad, '%.0fs' % (time.time() - t0), flush=True)
