# t06g (both images, clean pre-freckle stage): the dark maroon blot between two hair-strand tips above the lower back
# (box 866-877 x 836-847; review: linework low, pre-existing since v12). The strand outline coming down from above
# forks at y 835 into two lines, A (down-left into the tan strand's curled tip) and B (near-vertical, the cream
# strand's edge), and the 1-2 px wedge between them is filled with near-black maroon (76,33,35): a dark speck at 1x.
# Fix: one line, drawn row by row along a smooth centre line from the line above the fork (y 834) into the right
# side of the curled tip (y 844-845, x ~872.5), same 2.3 px horizontal weight, coverage anti-aliased. Left of it the
# tan strand's content (incl. its light inner rim) is shifted with the line, over the old wedge and line A; right of
# it the cream strand's content between B and the next outline is stretched to the new line. The curl's top cap
# (row 844, x 869-872) stays and closes the loop of the curled tip.
import sys, numpy as np
sys.path.insert(0,sys.path[0])
from geo import L,S
D=sys.path[0]+'/..'
K=np.array([5,1,1.]); WH=2.3
def ov(a0,a1,b0,b1): return max(0.0,min(a1,b1)-max(a0,b0))
def samp(row,x):
    i=int(np.floor(x)); f=x-i; return row[i]*(1-f)+row[i+1]*f
def hermite(ya,xa,ma,yb,xb,mb):
    h=yb-ya; ys=np.arange(ya,yb+1); t=(ys-ya)/h
    return dict(zip(ys,(2*t**3-3*t**2+1)*xa+(t**3-2*t**2+t)*ma*h+(-2*t**3+3*t**2)*xb+(t**3-t**2)*mb*h))
# measured centres (index coords) of the old lines
XA={844:870.0,835:874.8,836:873.6,837:872.8,838:872.9,839:872.5,840:871.8,841:871.2,842:870.8,843:870.5}
XB={844:874.0,835:874.8,836:875.0,837:875.0,838:875.5,839:875.0,840:875.0,841:874.3,842:874.0,843:874.0}
XN=hermite(834,876.0,-0.55,845,872.5,-0.15)
for t in 'BC':
    img=L(D+f'/stages2/{t}_t06f.png'); out=img.copy(); lm=img.mean(-1); n=0
    for y in range(835,845):
        row=img[y]; xn=XN[y]; xa=XA[y]; xb=XB[y]
        # right boundary of the cream strand: first dark pixel right of B
        xe=next(x for x in range(int(xb)+2,int(xb)+12) if lm[y,x]<130)-0.5
        r0=xn+WH/2; b0=xb+1.4                                   # new / old start of the clean cream interior
        for x in range(int(np.floor(xn-WH/2-4)),int(np.ceil(xe))):
            if x>=xe-0.5: break
            if y==844 and x<873: continue                     # the curl's top cap is kept
            cov=ov(x-.5,x+.5,xn-WH/2,xn+WH/2)
            fl=ov(x-.5,x+.5,-1e9,xn-WH/2); fr=ov(x-.5,x+.5,xn+WH/2,1e9)
            # left: tan strand, shifted with the line (identity again 4 px out)
            tl=(xn-WH/2)-x; sh=(xn-xa)*max(0.0,min(1.0,(4.0-tl)/2.0)) if tl>2 else (xn-xa)
            lsrc=min(x-sh, xa-1.4)
            # right: cream strand, stretched from [b0, xe] onto [r0, xe]
            rsrc=b0+max(x-r0,0)*(xe-b0)/max(xe-r0,1e-3)
            col=cov*K+fl*samp(row,lsrc)+fr*samp(row,rsrc)
            if np.abs(col-out[y,x]).max()>0: n+=1
            out[y,x]=col
    # the curl's top cap: no light rim bar above it (plain tan fill), and a rounded top-left corner
    T=np.median(img[836:843,862:868].reshape(-1,3),0)
    out[843,868]=T; out[843,869]=T; out[844,869]=0.6*K+0.4*T; n+=3
    S(out,D+f'/stages2/{t}_t06g.png'); print(t,'px changed',n)
