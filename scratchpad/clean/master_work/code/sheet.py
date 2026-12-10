"""sheet.py out.png key x0 y0 x1 y1 zoom [methods...]  -- 1x final coords; zoom relative to 1x. Methods read <dir>/<key>_2x.png."""
import sys, json, numpy as np, cv2
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
S = CL + '/..'
boxes = json.load(open(CL + '/crops/crops.json'))['boxes_x0y0x1y1']
DIRS = {'E': CL + '/trial_E', 'F': CL + '/master_work/trial_F', 'F2': CL + '/master_work/trial_F2'}
out, key = sys.argv[1], sys.argv[2]; x0, y0, x1, y1, z = map(float, sys.argv[3:8]); meths = sys.argv[8:] or ['E', 'F']
fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')
bx0, by0 = boxes[key][:2]
panels = []
o = fin[int(y0):int(y1), int(x0):int(x1)]
panels.append(('orig', cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4 if z <= 2 else cv2.INTER_CUBIC)))
for m in meths:
    im = cv2.imread(f'{DIRS[m]}/{key}_2x.png')
    c = im[int(2 * (y0 - by0)):int(2 * (y1 - by0)), int(2 * (x0 - bx0)):int(2 * (x1 - bx0))]
    panels.append((m, cv2.resize(c, None, fx=z / 2, fy=z / 2, interpolation=cv2.INTER_NEAREST if z >= 4 else cv2.INTER_AREA)))
H = max(p.shape[0] for _, p in panels); W = sum(p.shape[1] for _, p in panels) + 8 * (len(panels) - 1)
sheet = np.full((H + 20, W, 3), 255, np.uint8); x = 0
for n, p in panels:
    sheet[20:20 + p.shape[0], x:x + p.shape[1]] = p; cv2.putText(sheet, n, (x + 3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1); x += p.shape[1] + 8
cv2.imwrite(out, sheet)
