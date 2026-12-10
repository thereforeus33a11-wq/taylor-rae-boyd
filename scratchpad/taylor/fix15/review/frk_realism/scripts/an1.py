import json, numpy as np, cv2
FR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/review/frk_realism'
import sys
v=sys.argv[1]
M=np.load(R+'/masks/%s_masks.npz'%v)
names=json.load(open(R+'/masks/%s_partnames.json'%v))
print(v, 'parts', names, M['p_label'].max())
print('keys', M.files)
dots=json.load(open(FR+'/demo/%s_dots.json'%v))
xy=np.array([[d['x'],d['y']] for d in dots]); kind=np.array([d['kind'] for d in dots])
print('n dots', len(dots), 'kinds', np.bincount(kind))
zone=M['m_zone']; print('zone counts', np.bincount(zone.ravel()))
seg=M['p_seg']; print('seg uniq', np.unique(seg)[:40])
