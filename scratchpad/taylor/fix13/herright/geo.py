import numpy as np, cv2, sys
from PIL import Image
T='/home/user/kyoko-agent/taylor/'
H,Wd=2496,1664
ys,ys2=2385.5,2402.0
s=(2402.0-89.0)/(2385.5-111.0)
xs=float(sys.argv[1]) if len(sys.argv)>1 else 890.0
dx=float(sys.argv[2]) if len(sys.argv)>2 else 0.0
def tf(a):
    # forward: x'=xs+dx+s*(x-xs); y'=ys2+s*(y-ys)
    M=np.array([[s,0,xs+dx-s*xs],[0,s,ys2-s*ys]],np.float32)
    return cv2.warpAffine(a,M,(Wd,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),M
if __name__=='__main__':
    for nm,p in [('c',T+'herright_v12.png'),('b',T+'bare_v12/herright_bare.png')]:
        a=np.array(Image.open(p).convert('RGB'))
        o,M=tf(a)
        Image.fromarray(o).save('w/geo_%s.png'%nm)
    print('s',s,'M',M)
