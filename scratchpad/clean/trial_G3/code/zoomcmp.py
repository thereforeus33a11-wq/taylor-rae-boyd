"""zoomcmp.py out.png x0 y0 x1 y1 zoom label=path2x:box_origin_x,box_origin_y ...
Shows the same 1x region from several 2x images (each with its own 1x origin) side by side, nearest-neighbour."""
import sys, cv2, numpy as np
out = sys.argv[1]; x0, y0, x1, y1, z = map(float, sys.argv[2:7]); z = int(z)
tiles = []
for a in sys.argv[7:]:
    lab, rest = a.split('=', 1); p, o = rest.rsplit(':', 1); ox, oy = map(int, o.split(','))
    im = cv2.imread(p)
    sc = 2 if '_1x' not in p and 'final_' not in p else 1
    c = im[int((y0 - oy) * sc):int((y1 - oy) * sc), int((x0 - ox) * sc):int((x1 - ox) * sc)]
    c = cv2.resize(c, None, fx=z / sc, fy=z / sc, interpolation=cv2.INTER_NEAREST)
    c = cv2.copyMakeBorder(c, 22, 4, 4, 4, cv2.BORDER_CONSTANT, value=(40, 40, 40))
    cv2.putText(c, lab, (6, 16), 0, 0.5, (0, 255, 255), 1)
    tiles.append(c)
cv2.imwrite(out, np.hstack(tiles) if len(tiles) < 4 else np.vstack([np.hstack(tiles[i:i + 3] + [np.zeros_like(tiles[0])] * (3 - len(tiles[i:i + 3]))) for i in range(0, len(tiles), 3)]))
