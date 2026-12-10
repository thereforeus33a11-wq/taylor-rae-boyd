#!/usr/bin/env python3
"""validate_qgate.py - re-run qgate on the validation set and print a table.

Expected: v14 vs itself PASS on everything; v15face FAIL on a, b, c;
a 1 px Gaussian blur of v14 FAIL on a, b, c. The rotation rows show what the
allowed operations cost before any re-sharpening.
Writes measure/validate/summary.json.  Usage: python validate_qgate.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qgate  # noqa: E402

ROOT = qgate.ROOT
V = os.path.join(HERE, '..', 'measure', 'validate')
CASES = [
    ('v14 clothed (self)', os.path.join(ROOT, 'fix14/front/clothed_v14.png')),
    ('v14 bare (self)', os.path.join(ROOT, 'fix14/front/bare_v14.png')),
    ('v15face clothed', os.path.join(ROOT, 'fix15/front_face/clothed_v15face.png')),
    ('v15face bare', os.path.join(ROOT, 'fix15/front_face/bare_v15face.png')),
    ('v14 clothed, 1px blur in mask', os.path.join(V, 'clothed_v14_blur1_inmask.png')),
    ('v14 bare, 1px blur in mask', os.path.join(V, 'bare_v14_blur1_inmask.png')),
    ('v14 clothed, 1px blur whole', os.path.join(V, 'clothed_v14_blur1_whole.png')),
    ('v14 clothed, wedge filled (sim)', os.path.join(V, 'clothed_v14_wedgefill.png')),
    ('4x Lanczos round trip, 0 deg', os.path.join(V, 'clothed_v14_rot0_lanczos.png')),
    ('4x Lanczos rotate 5 deg', os.path.join(V, 'clothed_v14_rot5_lanczos.png')),
    ('4x rotate 5 deg, area down', os.path.join(V, 'clothed_v14_rot5_area.png')),
    ('rotate 5 + edge-limited sharpen 0.8', os.path.join(V, 'clothed_v14_rot5_lanczos_els0.8.png')),
    ('rotate 5 + edge-limited sharpen 1.5', os.path.join(V, 'clothed_v14_rot5_lanczos_els1.5.png')),
]


def main():
    out = []
    hdr = '%-38s %-5s | %-27s | %-6s | %-6s | %-13s | %-13s | %-3s' % (
        'case', 'all', 'a: med/p75/ink', 'b lap%', 'c cnt', 'c contrast', 'd skin/iris %', 'e')
    print(hdr)
    print('-' * len(hdr))
    for name, p in CASES:
        if not os.path.exists(p):
            print('%-38s missing' % name)
            continue
        res, mr, mc = qgate.run(p, quiet=True)
        ch = {c['name']: c for c in res['checks']}

        def r(sub):
            for k, c in ch.items():
                if k.startswith(sub):
                    return c
        a1, a2, a3 = r('ink edge width, median'), r('ink edge width, 75th'), r('ink blackness')
        b = r('Laplacian variance (face box minus')
        c1, c2 = r('freckle dot count'), r('freckle mean contrast, strongest')
        d1, d2 = r('skin saturation'), r('iris saturation')
        e = r('pixels changed outside')
        f = lambda c: 'P' if c['result'] == 'PASS' else 'F'  # noqa: E731
        sk = 100 * (mc['skin_sat'] - mr['skin_sat']) / mr['skin_sat']
        ir = 100 * (mc['iris_sat'] - mr['iris_sat']) / mr['iris_sat']
        line = '%-38s %-5s | %s%s%s %5.2f/%5.2f/%5.1f | %s %5.1f | %s %3d | %s %5.1f/%5.1f | %s %+4.1f/%+4.1f | %s' % (
            name, res['verdict'], f(a1), f(a2), f(a3), mc['edge_width_median'], mc['edge_width_p75'],
            mc['ink_level_median'], f(b), 100 * mc['lap_var'] / mr['lap_var'], f(c1), mc['freckle_count'],
            f(c2), c2['cand'], c2['ref'], f(d1) + f(d2), sk, ir, f(e))
        print(line)
        out.append(dict(case=name, path=p, verdict=res['verdict'], checks=res['checks']))
    with open(os.path.join(V, 'summary.json'), 'w') as fh:
        json.dump(out, fh, indent=1, default=float)


if __name__ == '__main__':
    main()
