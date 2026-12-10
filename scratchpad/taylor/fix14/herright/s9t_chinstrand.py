# s9t: L83/84, the hanging hair strand under the chin (both images). The background flood of an earlier round ate
# the strand's thin right-edge ink line and its cream rim for rows ~417-447 (the strand butts straight onto the
# background, and a faint ghost of the line was left in the background of the bare). The v12 drawing (her-left
# mirrored, pixel-aligned here: rows 446-456 match v14 exactly) still has them, so per row the cream rim, the
# line and its anti-aliasing are taken from v12; v12's light halo outside the line becomes background; at the top
# the line runs into the jaw shadow's existing edge (kept); at the bottom it joins the existing line (row 448+).
import sys; sys.path.insert(0,'tools')
from lib14 import *
R=load('w/ref_L12c.png'); LR=lum(R)
def fix(I):
    O=I.copy(); LI=lum(I)
    for y in range(417,448):
        if y<=418:
            xs,xe=879,888
            O[y,xs:xe+1]=R[y,xs:xe+1]
            continue
        if y==419:
            O[y,879:886]=R[y,879:886]; O[y,886]=0.5*R[y,886]+0.5*I[y,886]
            continue
        m=879+int(np.argmin(LR[y,879:888]))
        x=m-1
        while LR[y,x]<175 and x>m-3: x-=1  # the line's inner anti-aliasing
        while LR[y,x]>=175: x-=1           # the cream rim
        xs=x+1
        O[y,xs:m+2]=R[y,xs:m+2]
        for x in range(m+1,m+5):
            if x==m+1 and LR[y,x]<=201: continue
            if y<=421 and x>=887: continue                       # jaw shadow edge, kept
            O[y,x]=BGC
        # ghost of the old line left in the background (bare) right of the new line
        for x in range(m+2,890):
            if y>421 and LI[y,x]<200 and LI[y,x]>120: O[y,x]=BGC
    return O
C=load('w/s9s_C.png'); B=load('w/s9s_B.png')
C2=fix(C); B2=fix(B)
print('C2 vs B2 in strand', np.abs(C2[417:448,876:892]-B2[417:448,876:892]).max())
save(C2,'w/s9t_C.png'); save(B2,'w/s9t_B.png')
