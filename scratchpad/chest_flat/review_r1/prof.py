import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
def front_contour(A, side, y0, y1, xr):
    # background estimate
    out={}
    for y in range(y0,y1):
        row=A[y]
        bg=np.median(A[y, (xr[0]-60 if side=='L' else xr[1]+20):(xr[0]-20 if side=='L' else xr[1]+60)],axis=0) if False else None
        lum=row.mean(1)
        sat=row.max(1)-row.min(1)
        fg=(lum<120)|(sat>40)
        xs=np.nonzero(fg[xr[0]:xr[1]])[0]
        if len(xs)==0: out[y]=None; continue
        out[y]= xr[0]+ (xs.min() if side=='L' else xs.max())
    return out
for v,side,xr in [('hisleft','L',(450,900)),('hisright','R',(780,1250))]:
    A=load(f'{S}/venice_help/turnaround/final/clothed_{v}.png'); B=load(f'{S}/chest_flat/final/clothed_{v}.png')
    print(v, 'bg sample', A[700,500 if side=='L' else 1200])
    ca=front_contour(A,side,500,960,xr); cb=front_contour(B,side,500,960,xr)
    for y in range(500,960,10):
        print(y, ca[y], cb[y], A[y, ca[y]] if ca[y] else '', B[y,cb[y]] if cb[y] else '')
