import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'9a2d88df-image.jpg').convert('RGB')).astype(np.float32)
x0,y0,x1,y1=280,1680,1660,2300
c=im[y0:y1,x0:x1]; R,G,B=c[...,0],c[...,1],c[...,2]
gr=G/np.maximum(R,1)
skin=(R>140)&(R>G)&(G>B)&(R-B>25)
denim=(B>R+5)&(B>90)
ink=(R+G+B)<200
pale=skin&(gr>0.765)
tan=skin&(gr<0.735)
pm=ndi.binary_closing(pale|ink&False,structure=np.ones((9,9)))
pm=ndi.binary_opening(pm,structure=np.ones((5,5)))
dd=ndi.distance_transform_edt(~ndi.binary_dilation(denim|ink,iterations=1))
# boundary: pale pixels with tan within 4px
tm=ndi.binary_opening(tan,structure=np.ones((5,5)))
near_tan=ndi.binary_dilation(tm,iterations=4)
bd=pm&near_tan&(dd<200)
ys,xs=np.where(bd)
X=xs+x0; Y=ys+y0; T=dd[ys,xs]
# The thickness at boundary = distance to nearest denim/ink. Report by x bins for each cheek, using 'upper' crescent only (y range)
for name,xa,xb in [('left',330,940),('right',1040,1560)]:
    print(name)
    for xb0 in range(xa,xb,40):
        m=(X>=xb0)&(X<xb0+40)
        if m.sum()<5: print(' x%4d-%4d none'%(xb0,xb0+40)); continue
        # keep the topmost boundary cluster (closest to hem) -> use median of T among boundary pts with minimal y? take percentile
        print(' x%4d-%4d n=%4d y~%4d  thick p25/50/75 = %5.1f %5.1f %5.1f'%(xb0,xb0+40,m.sum(),np.median(Y[m]),*np.percentile(T[m],[25,50,75])))
np.save('c7_bd.npy',np.stack([X,Y,T]))
