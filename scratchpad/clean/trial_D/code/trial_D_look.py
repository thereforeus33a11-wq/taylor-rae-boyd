"""look sheets for trial D: 1x (all crops: original | C 1x | D 1x), 2x per crop, 4x and 8x zooms (original | CUGAN | C | D)."""
import json, sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_D/code')
from zoom import zoom
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
keys = ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']
rows = []
for k in keys:
    ims = [cv2.imread(f'{S}/crops/{k}.png'), cv2.imread(f'{S}/trial_C/{k}_1x.png'), cv2.imread(f'{S}/trial_D/{k}_1x.png')]
    sep = np.full((ims[0].shape[0], 4, 3), (0, 200, 0), np.uint8)
    rows.append(np.concatenate([ims[0], sep, ims[1], sep, ims[2]], 1))
W = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 4), (0, W - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(S + '/trial_D/look/all_1x.png', np.concatenate(rows, 0))
B = json.load(open(S + '/crops/crops.json'))['boxes_x0y0x1y1']
P4 = ('orig', 'cugan', 'C', 'D')
for k in keys: zoom(k, B[k], 2, f'{k}_2x_cmp.png', ('orig', 'C', 'D'))
for v in ['E1_MA', 'E1_MB', 'E2_MA']: zoom('c1_face_' + v, B['c1_face'], 2, f'c1_face_{v}_2x_cmp.png', ('orig', 'D'))
for a in [('c1_face', (875, 310, 1065, 365), 4, 'z4_eyes.png'), ('c1_face', (900, 410, 1000, 465), 4, 'z4_mouth_fangs.png'),
          ('c1_face', (870, 350, 1050, 400), 4, 'z4_cheeks.png'), ('c2_ears_choker', (830, 395, 880, 470), 4, 'z4_rear.png'),
          ('c1_face', (1035, 380, 1080, 455), 4, 'z4_lear.png'), ('c2_ears_choker', (860, 485, 1055, 535), 4, 'z4_choker.png'),
          ('c3_hand_cuff', (300, 1140, 470, 1270), 4, 'z4_cuff.png'), ('c3_hand_cuff', (130, 1280, 330, 1460), 4, 'z4_hand_nails.png'),
          ('c4_belt_navel_hem', (900, 1060, 990, 1150), 4, 'z4_navel.png'), ('c4_belt_navel_hem', (760, 1150, 1140, 1270), 4, 'z4_belt.png'),
          ('c4_belt_navel_hem', (760, 990, 1140, 1080), 4, 'z4_teehem.png'), ('c5_boot_jeanshem', (960, 2390, 1180, 2560), 4, 'z4_jeanshem_shaft.png'),
          ('c5_boot_jeanshem', (950, 2700, 1200, 2850), 4, 'z4_boot_toe.png'),
          ('c1_face', (1024, 274, 1044, 295), 8, 'z8_brow_stud.png'), ('c1_face', (915, 382, 942, 410), 8, 'z8_nose.png'),
          ('c1_face', (1048, 388, 1068, 408), 8, 'z8_ear_ball.png'), ('c2_ears_choker', (940, 498, 968, 524), 8, 'z8_choker_stud.png'),
          ('c2_ears_choker', (875, 494, 925, 520), 8, 'z8_choker_spikesL.png'), ('c3_hand_cuff', (365, 1192, 398, 1226), 8, 'z8_cuff_dome.png'),
          ('c4_belt_navel_hem', (934, 1064, 958, 1112), 8, 'z8_navel_balls.png'), ('c4_belt_navel_hem', (900, 1208, 945, 1232), 8, 'z8_buckle_prong.png'),
          ('c3_hand_cuff', (140, 1395, 230, 1455), 8, 'z8_nail_tips.png'), ('c1_face', (910, 428, 935, 460), 8, 'z8_fang.png'),
          ('c1_face', (930, 315, 975, 350), 8, 'z8_lid_strand.png')]:
    zoom(*a, P4)
print('ok')
