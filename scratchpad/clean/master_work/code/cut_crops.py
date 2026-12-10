"""Cut the five trial crops out of the E2_MB masters (2x and 1x) for the (d) measure and look sheets."""
import json, cv2, os
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
D = CL + '/master_work/master_crops'; os.makedirs(D + '/measure/look', exist_ok=True)
boxes = json.load(open(CL + '/crops/crops.json'))['boxes_x0y0x1y1']
m2 = cv2.imread(CL + '/master_2x/final_E2_MB_2x.png'); m1 = cv2.imread(CL + '/master_1x/final_E2_MB_1x.png')
for k in ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']:
    x0, y0, x1, y1 = boxes[k]
    cv2.imwrite(f'{D}/{k}_2x.png', m2[2 * y0:2 * y1, 2 * x0:2 * x1]); cv2.imwrite(f'{D}/{k}_1x.png', m1[y0:y1, x0:x1])
    cv2.imwrite(f'{D}/{k}_k10_1x.png', cv2.resize(m2[2 * y0:2 * y1, 2 * x0:2 * x1], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA))
