import sys, numpy as np, cv2
sys.path.insert(0, '.')
exec(open('probe.py').read().split("for (x, y) in pts:")[0])
x0_, y0_, x1_, y1_ = [int(v) for v in sys.argv[4].split(',')]
D = d['D']; O = d['O']; dom = d['dom']
for y in range(y0_, y1_):
    j = y - y0
    print(y, ''.join('O' if O[j, x - x0] else ('d' if dom[j, x - x0] == 1 else ('r' if dom[j, x - x0] == 2 else '.')) for x in range(x0_, x1_)))
