import numpy as np, sys, json
from PIL import Image
from warp import silhouette, flip
F = 1663
# front-faces-left frame coordinates
GEO = {
 'hisleft':  dict(A=(565, 803), B=(864, 669), Hy=840, x0=560, x1=900),
 'hisright': dict(A=(532, F-851), B=(852, F-974), Hy=816, x0=F-1150, x1=F-800),
}
def measure(path, n):
    g = GEO[n]
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    if n == 'hisright': a = flip(a)
    (yA, xA), (yB, xB) = g['A'], g['B']
    ys = np.arange(yA, yB + 1)
    c = silhouette(a, yA, yB + 1, g['x0'], g['x1'])
    chord = xA + (xB - xA) * (ys - yA) / (yB - yA)
    ahead = chord - c                          # px ahead of chord (horizontal)
    th = np.arctan2(abs(xB - xA), (yB - yA))
    perp = ahead * np.cos(th)
    i = int(np.nanargmax(perp))
    # straight line A -> hem front H
    Hy = g['Hy']; xH = c[Hy - yA]
    lineH = xA + (xH - xA) * (ys - yA) / (Hy - yA)
    m = ys <= Hy
    aheadH = (lineH - c)[m]
    j = int(np.nanargmax(aheadH))
    # chest-only zone: rows from A+40 to hem (excludes the neck-base corner)
    return dict(proj_perp_max=round(float(perp[i]), 1), at_y=int(ys[i]),
                proj_horiz_max=round(float(ahead[i]), 1),
                chord_angle_deg=round(float(np.degrees(th)), 1),
                swell_vs_neck_to_hem_line=round(float(aheadH[j]), 1), swell_at_y=int(ys[m][j]),
                hem_front_x=float(xH))
if __name__ == '__main__':
    tag = sys.argv[1]
    out = {}
    for n in GEO:
        out[n] = {'before': measure('orig/clothed_%s.png' % n, n),
                  'after': measure('%s_%s.png' % (n, tag) if tag != 'final' else '../final/clothed_%s.png' % n, n)}
    print(json.dumps(out, indent=1))
