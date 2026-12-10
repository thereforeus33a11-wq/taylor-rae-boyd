"""zoom_G.py crop x0 y0 x1 y1 scale out [methods...] -- coords in final 1x. scale 1 = the 1x outputs; 2/4/8 = the 2x
outputs nearest-neighbour enlarged to that zoom over 1x. Methods: orig (Lanczos 2x / the 1x crop), E, G1, G2, GE,
R1/R2 (the raw pod redraws, before the lock)."""
import sys, json, cv2, numpy as np
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
S = CL.rsplit('/clean', 1)[0]
G = CL + '/trial_G'
boxes = json.load(open(CL + '/crops/crops.json'))['boxes_x0y0x1y1']
SRC = dict(E=CL + '/trial_E', G1=G + '/G1', G2=G + '/G2', GE=G + '/GE', R1=G + '/stages/G1', R2=G + '/stages/G2')
cr = sys.argv[1]; x0, y0, x1, y1, sc = map(int, sys.argv[2:7]); out = sys.argv[7]
meths = sys.argv[8:] or ['orig', 'E', 'G1', 'G2', 'GE']
bx0, by0, bx1, by1 = boxes[cr]
fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')
tiles = []
for m in meths:
    if sc == 1:
        im = fin[by0:by1, bx0:bx1] if m == 'orig' else (cv2.imread(f'{SRC[m]}/{cr}_1x.png') if m[0] != 'R' else
             cv2.resize(cv2.imread(f'{SRC[m]}/{cr}_redraw_2x.png'), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
        t = im[y0 - by0:y1 - by0, x0 - bx0:x1 - bx0]
    else:
        if m == 'orig':
            o = fin[by0:by1, bx0:bx1]; im = cv2.resize(o, (o.shape[1] * 2, o.shape[0] * 2), interpolation=cv2.INTER_LANCZOS4)
        elif m[0] == 'R':
            im = cv2.imread(f'{SRC[m]}/{cr}_redraw_2x.png')
        else:
            im = cv2.imread(f'{SRC[m]}/{cr}_2x.png')
        t = im[2 * (y0 - by0):2 * (y1 - by0), 2 * (x0 - bx0):2 * (x1 - bx0)]
        f = sc // 2
        if f > 1:
            t = cv2.resize(t, (t.shape[1] * f, t.shape[0] * f), interpolation=cv2.INTER_NEAREST)
    t = cv2.copyMakeBorder(t, 22, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(t, m, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    tiles.append(t)
H = max(t.shape[0] for t in tiles)
tiles = [cv2.copyMakeBorder(t, 0, H - t.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
cv2.imwrite(out, np.hstack(tiles))
