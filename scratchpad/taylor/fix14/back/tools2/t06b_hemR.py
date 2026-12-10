# t06b (clothed only, on the clean pre-freckle stage): her-right leg-opening hem x 962-1010 came out ~0.5-0.8 px thinner
# than v13 (and than the mirrored her-left hem) after the t01 re-edge. Move its skin-side edge down by up to 0.65 px
# (smooth ramp in/out), repainting by coverage: ink over the bare skin colour (clothed skin == bare skin here).
import numpy as np
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
C=np.array(Image.open(D+'/stages2/C_t06.png').convert('RGB')).astype(float)
B=np.array(Image.open(D+'/stages2/B_t06.png').convert('RGB')).astype(float)
lum=lambda p: 0.299*p[...,0]+0.587*p[...,1]+0.114*p[...,2]
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
out=C.copy(); log=[]
for x in range(960,1012):
    dl=0.65*ss(960,972,x)*(1-ss(998,1011,x))
    if dl<0.02: continue
    col=C[:,x]; l=lum(col)
    yc=None
    for y in range(1130,1080,-1):
        if l[y]<90 and col[y+3,0]>col[y+3,2]+30: yc=y; break
    if yc is None: log.append((x,'none')); continue
    ink=col[yc-3:yc+1][l[yc-3:yc+1].argmin()]
    sk=B[yc+5,x]
    d=ink-sk
    a=np.clip(((col[yc:yc+5]-sk)@d)/(d@d),0,1)
    pos=yc+a.sum()          # edge: ink above pos, skin below
    newp=pos+dl
    for q in range(yc,yc+5):
        cov=np.clip(newp-q,0,1)
        if cov<=a[q-yc]+1e-3: continue
        out[q,x]=cov*ink+(1-cov)*B[q,x]
    log.append((x,round(pos,2),round(newp,2)))
Image.fromarray(np.clip(out+0.5,0,255).astype(np.uint8)).save(D+'/stages2/C_t06b.png')
Image.open(D+'/stages2/B_t06.png').save(D+'/stages2/B_t06b.png')
print(log[::6]); print('changed px',int((np.abs(out-C).max(-1)>0.5).sum()))
