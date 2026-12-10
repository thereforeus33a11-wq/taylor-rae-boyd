# s9c: back contour where the shoulder meets the upper arm (y 560-630), both images: the line jogged and was
# doubled/thick at y 582-600 (a ghost of the old hair line beside it, plus a dark tick). Redrawn as one smooth
# tapered stroke; the hair on the outer side and the rim/skin on the inner side are shifted to abut it.
import sys; sys.path.insert(0,'tools')
from lib14 import *
import reink as RK
C=load('w/s9b_C.png'); B=load('w/s9b_B.png')
ctrl=[(705.0,560),(706.6,565),(708.2,570),(709.5,574),(710.8,578),(712.5,582),(714.3,586),(715.8,590),(716.9,595),
      (717.7,600),(718.3,604),(718.8,608),(719.0,612),(719.3,620),(719.5,628),(719.7,636)]
out=[]
for I in (C,B):
    O=RK.reink(np.clip(I,0,255).astype(np.uint8),ctrl,R=6,thr=110,fixed_offset=0,csig=0,width=3.2,out='shift',K=5,endfade=6).astype(np.float32)
    out.append(O)
save(out[0],'w/s9c_C.png'); save(out[1],'w/s9c_B.png')
# leftover ghost of the old hair line in the hair beside the new stroke (x 709-715, y 588-603): restore the hair
# strands from the rows just below; and the dark remnant just inside the line at the tan-line junction
xc=lambda y: np.interp(y,[p[1] for p in ctrl],[p[0] for p in ctrl])
fin=[]
for I in out:
    L=lum(I); O=I.copy()
    for x in range(706,717):
        ref=np.median(I[604:615,x],axis=0)
        for y in range(586,604):
            if x<xc(y)-2.1 and L[y,x]<132:
                a=np.clip((132-L[y,x])/12,0,1)
                O[y,x]=a*ref+(1-a)*I[y,x]
    M=np.zeros((H,W),bool)
    for y in range(577,588):
        for x in range(int(np.ceil(xc(y)+2.0)),720):
            if L[y,x]<175: M[y,x]=True
    valid=np.zeros((H,W),bool); valid[570:596,708:728]=True; valid&=(L>175)&~M
    O=fill_masked(O,M,valid,sig=1.6,feather=0)
    fin.append(O)
# clothed: below the sleeve hem the skin is the same as the bare's; take it from there (no sleeve-white in the fill)
Cf=fin[0].copy(); Cr=out[0]
Lc=lum(Cr)
for y in range(577,590):
    for x in range(int(np.floor(xc(y)+1.0)),724):
        if y>=580 and Lc[y,x]>60: Cf[y,x]=fin[1][y,x]
        elif y<580: Cf[y,x]=Cr[y,x]
save(Cf,'w/s9c_C.png'); save(fin[1],'w/s9c_B.png')
