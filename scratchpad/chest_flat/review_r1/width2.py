import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def L(p): return np.asarray(Image.open(p).convert('L')).astype(int)
def edges(Lm,y,xl,xr,thr=90):
    x=xl
    while x>400 and not (Lm[y,x-3:x]>thr).all(): x-=1
    l=x
    x=xr
    while x<1300 and not (Lm[y,x+1:x+4]>thr).all(): x+=1
    return l,x
for v,xl,xr in [('front',725,960),('back',720,930)]:
    a=L(f'{S}/venice_help/turnaround/final/clothed_{v}.png'); b=L(f'{S}/chest_flat/final/clothed_{v}.png')
    print(v)
    for y in range(680,870,10):
        la,ra=edges(a,y,xl,xr); lb,rb=edges(b,y,xl,xr)
        print(f'  y{y}: orig {la}-{ra} ({ra-la})  new {lb}-{rb} ({rb-lb})')
