# t06e (clothed only, clean pre-freckle stage): the leg's rim band runs on past the ankle as a soft, smeared light streak
# beside the flip-flop strap on both inner heels (her-left x 712-730 y 2326-2372, her-right x 918-937 y 2330-2386).
# The bare image already has clean tan skin there and the clothed shows the same skin: take the bare pixel wherever the
# clothed pixel is not strap/ink (|C-B| < 70 and not dark) and is lighter or bluer than the bare skin.
import sys; sys.path.insert(0,sys.path[0])
from geo import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t06d.png'); C=L(D+'/stages2/C_t06d.png')
lu=lambda a: 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
out=C.copy(); n=0
for (x0,x1,y0,y1) in ((712,731,2326,2373),(918,938,2330,2387)):
    c=C[y0:y1,x0:x1]; b=B[y0:y1,x0:x1]
    m=(np.abs(c-b).max(2)<70)&(lu(c)>100)&isskin(b)&(lu(b)>90)&((lu(c)-lu(b)>4)|((c[...,2]-c[...,0])-(b[...,2]-b[...,0])>6))
    # only where the bare is plain skin (not its heel line / outline)
    bl=lu(B); ink=(bl<110).astype(np.uint8); nk=cv2.dilate(ink,np.ones((3,3),np.uint8))[y0:y1,x0:x1]>0
    m&=~nk
    o=out[y0:y1,x0:x1]; o[m]=b[m]; out[y0:y1,x0:x1]=o; n+=int(m.sum())
# her-left: the rest of the light streak runs over where the bare has its heel line, so fill those pixels with the
# smoothed bare tan (normalised blur of the bare skin without its lines) instead of the bare pixel
from scipy.ndimage import gaussian_filter
x0,x1,y0,y1=708,732,2322,2376
b=B[y0:y1,x0:x1]; c=out[y0:y1,x0:x1]
bsk=isskin(b)&(lu(b)>110)
w=gaussian_filter(bsk.astype(np.float32),2.5)
tanf=np.stack([gaussian_filter(b[...,k]*bsk,2.5) for k in range(3)],-1)/np.maximum(w,1e-4)[...,None]
plum=(c[...,0]>c[...,1]+20)&(c[...,2]>c[...,1])&(lu(c)<150)
m=(lu(c)>100)&~plum&isskin(c)&((lu(c)-lu(tanf)>5)|((c[...,2]-c[...,0])-(tanf[...,2]-tanf[...,0])>8))
hardC=cv2.dilate(((lu(C)<70)|((C[...,0]>C[...,1]+20)&(C[...,2]>C[...,1])&(lu(C)<150))).astype(np.uint8),np.ones((3,3),np.uint8))[y0:y1,x0:x1]>0
m&=~hardC
c[m]=tanf[m]; out[y0:y1,x0:x1]=c; n+=int(m.sum())
S(out,D+'/stages2/C_t06e.png'); Image.open(D+'/stages2/B_t06d.png').save(D+'/stages2/B_t06e.png')
print('clothed px',n)
