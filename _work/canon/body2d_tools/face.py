import json, numpy as np, os, sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d'
R=S+'/app/rig/'
r=json.load(open(R+'rig.json')); L=r['layers']; F=L['face']
px0,py0=r['plate_box'][:2]; mx0,my0=r['mouth_box'][:2]
PW,PH=256,288
def load(p): return np.array(Image.open(p).convert('RGBA')).astype(np.float64)/255
def over(dst, src, x=0, y=0, ga=1.0):
    # dst, src straight-alpha float; place src at (x,y)
    h,w=src.shape[:2]
    X0,Y0=max(0,x),max(0,y); X1,Y1=min(PW,x+w),min(PH,y+h)
    if X1<=X0 or Y1<=Y0: return
    s=src[Y0-y:Y1-y, X0-x:X1-x]; d=dst[Y0:Y1,X0:X1]
    sa=s[...,3:4]*ga; da=d[...,3:4]
    oa=sa+da*(1-sa)
    oc=np.where(oa>0,(s[...,:3]*sa+d[...,:3]*da*(1-sa))/np.maximum(oa,1e-9),0)
    d[...,:3]=oc; d[...,3:4]=oa
def blank(): return np.zeros((PH,PW,4))
def face(expr, mouth=None, blink=0.0, new=True, pieces=True, hair=True, lids=None):
    c=blank()
    base = (R+'layers/face/plates/') if new else (R+'plates/')
    over(c, load(base+expr+'.png'))
    if lids and expr=='neutral': over(c, load(R+f'plates/eye_{lids}.png'))
    if blink>0 and expr!='laugh':
        nm=R+(f'plates/closed_{expr}.png' if expr in r['closed'] else 'plates/eye_closed.png')
        over(c, load(nm), ga=blink)
    if mouth:
        mb=(R+'layers/face/mouths/') if new else (R+'mouths/')
        over(c, load(mb+mouth+'.png'), mx0-px0, my0-py0)
    if new and pieces:
        for id,f in F.items():
            pl=f['plates']; E=pl.get(expr, pl['neutral'])
            if mouth and 'mouths' in f: E=f['mouths'][mouth]
            spr=load(R+f['sprite']); pv=f['pivot']
            over(c, spr, int(round(E[0]-pv[0]))-px0, int(round(E[1]-pv[1]))-py0)
    if hair: over(c, load(R+'hair_front.png'))
    return c
def to8(c, bg=(201,201,203)):
    a=c[...,3:4]; rgb=c[...,:3]*255*a+np.array(bg)*(1-a)
    return np.clip(np.round(rgb),0,255).astype(np.uint8)
if __name__=='__main__':
    pass
