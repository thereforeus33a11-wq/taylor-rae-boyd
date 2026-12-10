"""zoom.py crop x0 y0 x1 y1 scale out [methods...]  -- coords in final 1x; shows the 2x outputs side by side,
nearest-neighbour enlarged so the 2x image is shown at <scale>/2 per 2x pixel (scale = zoom over 1x)."""
import sys, json, cv2, numpy as np
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
S = CL.rsplit('/clean', 1)[0]
boxes = json.load(open(CL + '/crops/crops.json'))['boxes_x0y0x1y1']
SRC = dict(orig=None, B=CL + '/trial_B', D=CL + '/trial_D', E=CL + '/trial_E', cugan=CL + '/trial_A/cugan')
cr = sys.argv[1]; x0, y0, x1, y1, sc = map(int, sys.argv[2:7]); out = sys.argv[7]
meths = sys.argv[8:] or ['orig', 'B', 'D', 'E']
bx0, by0, bx1, by1 = boxes[cr]
fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')
tiles = []
for m in meths:
    if m == 'orig':
        o = fin[by0:by1, bx0:bx1]; im = cv2.resize(o, (o.shape[1] * 2, o.shape[0] * 2), interpolation=cv2.INTER_LANCZOS4)
    else:
        im = cv2.imread(f'{SRC[m]}/{cr}_2x.png')
    t = im[2 * (y0 - by0):2 * (y1 - by0), 2 * (x0 - bx0):2 * (x1 - bx0)]
    f = max(sc // 2, 1) if sc >= 2 else 1
    t = cv2.resize(t, (t.shape[1] * f, t.shape[0] * f), interpolation=cv2.INTER_NEAREST) if sc >= 2 else cv2.resize(t, (t.shape[1] // 2, t.shape[0] // 2), interpolation=cv2.INTER_AREA)
    t = cv2.copyMakeBorder(t, 22, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(t, m, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    tiles.append(t)
cv2.imwrite(out, np.hstack(tiles))
