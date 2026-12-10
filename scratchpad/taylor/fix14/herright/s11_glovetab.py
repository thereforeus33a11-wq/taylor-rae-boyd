# s11 (found in the post-freckle 3x sweep; done on the CLEAN images, the freckles are re-applied afterwards with the
# tool, as its README requires): clothed only. Where the shorts' rear leg-opening band ends at the glove (x 725-730,
# y 1103-1114) a small light grey-blue "tab" hung below the band's bottom ink line, closed at its foot by a 3 px dark
# jog (rows 1113-1114, x 725-728): a leftover of the old glove-outline notch (inherited from v13). Below the band line
# this is skin (the bare shows skin there, the hand outline lies further right, x 733-736). The tab pixels and the jog
# take the bare's skin (shared skin); the glove outline's own anti-aliased left edge and the band line's lower AA keep
# their luminance (coverage) and take the skin's hue instead of the blue (never lighter). Bare unchanged.
import sys; sys.path.insert(0,'tools')
from lib14 import *
C=load('w/s10_clean_C.png'); B=load('w/s10_clean_B.png')
O=C.copy(); L=lum(C); Lb=lum(B)
INKa=np.array(INK,np.float32)
blue=lambda p: p[2]>p[0]+4
n_tab=n_jog=n_aa=0
rep=np.zeros(L.shape,bool)
for y in range(1103,1115):
    for x in range(724,731):
        p=C[y,x]
        if Lb[y,x]<180: continue                                   # bare must be skin here
        if y>=1104 and L[y,x]>95 and blue(p): O[y,x]=B[y,x]; rep[y,x]=True; n_tab+=1
# the jog: dark pixels left of the glove line's measured left edge on rows 1113-1114 (the glove line there runs at
# x 729-731, see s9s: centres 730.5 at y 1114, width 3.2)
for y,xs in ((1113,range(725,729)),(1114,range(725,729))):
    for x in xs:
        if L[y,x]<120 and Lb[y,x]>180: O[y,x]=B[y,x]; rep[y,x]=True; n_jog+=1
# AA pixels beside the replaced ones (band line's lower edge, glove line's left edge): keep luminance, skin hue
nb=cv2.dilate(rep.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~rep
for y,x in np.argwhere(nb):
    if not (1102<=y<=1115 and 723<=x<=731): continue
    if not (20<=L[y,x]<150): continue
    sk=B[y,x] if Lb[y,x]>180 else np.median(B[y,x-4:x-1],axis=0)
    ls=lum(sk[None])[0]; c=np.clip((ls-L[y,x])/max(ls-14,1),0,1)
    new=c*INKa+(1-c)*sk
    if lum(new[None])[0]<=L[y,x]+0.5 and np.abs(new-C[y,x]).max()>1: O[y,x]=new; n_aa+=1
print('tab px',n_tab,'jog px',n_jog,'aa px',n_aa)
# the glove line's left edge had a 1 px bite at rows 1107-1109 (edge at x 731 between x 730 above and below): filled
# darken-only to the coverage of the rows around it (x 730 ~0.75, x 731 solid), so the edge runs straight
Lo=lum(O); n_bite=0
for y in (1107,1108,1109):
    for x,cv in ((730,0.75),(731,0.97)):
        sk=B[y,x] if Lb[y,x]>180 else O[y,x-2]
        new=cv*INKa+(1-cv)*sk
        if lum(new[None])[0]<Lo[y,x]-0.5: O[y,x]=new; n_bite+=1
# three grey (unsaturated) anti-aliasing pixels on the glove line's inner side (732,1123), (729,1135), (728,1139)
# read as specks against the red: same luminance, with the hue of the line-to-red blend
n_g=0
for y,x in ((1123,732),(1135,729),(1139,728)):
    red=O[y,x+1]; lr=lum(red[None])[0]; l=lum(O[y:y+1,x])[0]
    c=np.clip((lr-l)/max(lr-14,1),0,1); new=c*INKa+(1-c)*red
    if abs(lum(new[None])[0]-l)<1.0: O[y,x]=new; n_g+=1
print('bite px',n_bite,'grey AA px',n_g)
Lo=lum(O)
for y in range(1100,1118): print(y,' '.join('%3d'%Lo[y,x] for x in range(716,736)))
save(O,'w/s11_clean_C.png'); save(B,'w/s11_clean_B.png')
x0,y0,x1,y1=708,1092,742,1126
def z(I): t=I[y0:y1,x0:x1]; return np.repeat(np.repeat(t,8,0),8,1)
sep=np.full(((y1-y0)*8,6,3),255.0); sep[...,1]=0
save(np.concatenate([z(C),sep,z(O),sep,z(B)],1),'v/items/s11.png')
