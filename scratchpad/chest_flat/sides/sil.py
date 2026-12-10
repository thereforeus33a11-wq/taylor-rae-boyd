from PIL import Image
import numpy as np, sys
def front_edge(a, y, side, x0, x1, thr=30):
    bg = np.array([176,175,173])
    row = a[y]
    xs = range(x0, x1) if side=='L' else range(x1, x0, -1)
    for x in xs:
        if np.abs(row[x]-bg).max() > thr:
            return x
    return None
if __name__=='__main__':
    for n,side,x0,x1 in [('hisleft','L',560,900),('hisright','R',800,1150)]:
        a=np.asarray(Image.open(sys.argv[1] if len(sys.argv)>1 else 'orig/clothed_%s.png'%n)).astype(int)
        print(n)
        print(' '.join('%d:%s'%(y,front_edge(a,y,side,x0,x1)) for y in range(440,1000,8)))
