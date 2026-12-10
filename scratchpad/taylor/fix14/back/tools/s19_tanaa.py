# s19: anti-alias the tan lines (both images). They are crisp single steps (good) but were drawn from hard masks,
# so shallow stretches show 2-4 px stair-steps. The tan/pale class map is smoothed slightly (sub-pixel), then
# re-rendered with supersampled coverage: still one crisp 1-px step, no staircase. Only skin pixels next to a
# tan/pale boundary change; ink, rim band, clothing and the background are untouched.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s18')
def gr(p): return p[...,1]/np.maximum(p[...,0],1)
REG=(560,400,1110,2290)     # torso, buttocks, legs (hands and feet have their own lines)
def tanaa(img):
    x0,y0,x1,y1=REG
    I=img[y0:y1,x0:x1].copy(); h,w=I.shape[:2]
    l=lum(I); g=gr(I)
    skin=(l>=120)&(I[...,0]-I[...,2]>25)&(np.abs(I-BG).max(2)>=8)&(g>0.55)&(g<0.9)
    near_ink=dil(l<120,1)|dil((I[...,2]>=I[...,0]-30)&(l>120),2)   # ink and rim band (+ their anti-aliasing)
    valid=skin&~near_ink
    tan=valid&(g<0.755); pale=valid&(g>=0.755)
    # boundary zone: valid pixels within 2 px of both classes
    zone=valid&dil(tan,2)&dil(pale,2)
    zone[900-y0:962-y0,640-x0:1005-x0]=False      # waist line: straight and crisp already (spine wash must not become a bump)
    # smoothed class map (normalised over valid pixels)
    s=1.8
    num=cv2.GaussianBlur(tan.astype(np.float32),(0,0),s); den=cv2.GaussianBlur(valid.astype(np.float32),(0,0),s)
    soft=num/np.maximum(den,1e-4)
    SS=4
    up=cv2.resize(soft,(w*SS,h*SS),interpolation=cv2.INTER_CUBIC)
    a=cv2.resize((up>0.5).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)
    # colours on each side from the class cores (1 px in from the boundary)
    tc=tan&~dil(pale,1); pc=pale&~dil(tan,1)
    ft,wt=smooth_field(I,tc,1.2); fp,wp=smooth_field(I,pc,1.2)
    ft2,_=smooth_field(I,tc,3.0); fp2,_=smooth_field(I,pc,3.0)
    ft=np.where((wt>0.02)[...,None],ft,ft2); fp=np.where((wp>0.02)[...,None],fp,fp2)
    new=ft*a[...,None]+fp*(1-a[...,None])
    ch=zone&(np.abs(new-I).max(2)>2)
    I[ch]=new[ch]
    out=img.copy(); out[y0:y1,x0:x1]=I
    return out,int(ch.sum())
C2,a=tanaa(C); B2,b=tanaa(B)
print('changed C',a,'B',b)
stage_save('s19',C2,B2)
