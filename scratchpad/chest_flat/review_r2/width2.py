import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
def nontee(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]; l=(r*299+g*587+b*114)/1000
    skin=(r-b>25)&(l>70)
    bg=(l>150)&(np.abs(r-b)<15)&(np.abs(r-g)<15)
    return skin|bg
def edges(m,y,cx):
    row=m[y]
    def e(d):
        x=cx
        while 2<x<1660:
            if row[x] and row[x+d] and row[x+2*d]: return x
            x+=d
        return -1
    return e(-1),e(1)
A=nontee(O+'clothed_front.png'); B=nontee(F+'clothed_front.png')
for y in range(680,841,5):
    la,ra=edges(A,y,840); lb,rb=edges(B,y,840)
    print(y,f'before {la:4d}-{ra:4d} w{ra-la:3d} | after {lb:4d}-{rb:4d} w{rb-lb:3d}')
