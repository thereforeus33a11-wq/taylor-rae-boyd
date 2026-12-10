import sys, numpy as np
sys.path.insert(0, '.')
import front_fix as FF
from scipy.interpolate import PchipInterpolator
from PIL import Image
S = FF.SF.S
s2 = np.asarray(Image.open(S + '/chest_swell/levels/s2/front.png').convert('RGB'))
r2, d2 = FF.shade_report(s2)
lob2 = np.mean([r2[765][1], r2[780][1], r2[900][1], r2[915][1]])
VAR = {
 'A': ([0, 40, 70, 95, 115, 130, 145, 165, 185], [783, 784, 784, 781, 777, 773, 767, 756, 742]),
 'B': ([0, 40, 70, 90, 110, 125, 140, 160, 185], [783, 784, 784, 782, 777, 771, 764, 752, 736]),
 'C': ([0, 40, 65, 85, 105, 120, 135, 155, 185], [783, 784, 784, 782, 777, 771, 764, 752, 732]),
}
for name in sys.argv[1].split(','):
    for shade in [float(v) for v in sys.argv[2].split(',')]:
        for uf in [tuple(int(t) for t in v.split('-')) for v in sys.argv[3].split(',')]:
            FF._line = PchipInterpolator(*VAR[name])
            _orig = FF.field_new
            def fn(shade_, lift, c0=0.55, u_fade=uf, **kw): return _orig(shade_, lift, c0, u_fade)
            FF_field = fn
            o8, info = FF.build.__wrapped__(shade) if hasattr(FF.build, '__wrapped__') else (None, None)
            # inline build with u_fade
            c = FF.SF.load(); f = c['f']
            a, pmax = FF.SF.panel_warp(f, FF.S2['p'])
            import cv2
            Mp = FF.SF.inner_taper(6, 4.0); l = FF.SF.lum(a)
            base = np.maximum(cv2.GaussianBlur(l, (0, 0), 8), 6); alpha = np.clip((l - base - 6) / 25, 0, 1)
            Fl = _orig(shade, FF.S2['lift'], 0.55, uf) + FF.gD_split(FF.S2['g'])
            a = a * (1 + Fl * Mp * (1 - alpha) / base)[..., None]
            o8 = np.clip(np.round(a), 0, 255).astype(np.uint8); o8[~c['poly']] = c['f8'][~c['poly']]
            for sig in (6.0, 10.0):
                xs = [690, 700, 710, 720, 735, 750, 765, 780, 795, 810, 825, 840, 855, 870, 885, 900, 915, 930, 945, 960, 970, 980, 990]
                r, d = FF.shade_report(o8, sig, xs)
                lob = np.mean([r[765][1], r[780][1], r[900][1], r[915][1]])
                print(f'{name} sh{shade} uf{uf} sig{sig}:', ' '.join(f'{x}:{y}/{v}' for x, (y, v) in r.items()))
                if sig == 6.0: print('   lobes %.2f ratio-to-s2 %.2f centre %.2f ratio %.2f' % (lob, lob / lob2, r[840][1], r[840][1] / lob))
            np.save(S + f'/chest_swell/fix/tmp_front_{name}_{shade}_{uf[0]}.npy', o8)
