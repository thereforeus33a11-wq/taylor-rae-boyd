# Independent re-implementation of live/js/rig.js composeFace for review (reads the rig only).
import json, sys
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig_him/rig/'
M=json.load(open(R+'rig.json'))
px0,py0,px1,py1=M['plate_box']; mx0,my0,_,_=M['mouth_box']
PW,PH=px1-px0,py1-py0
_cache={}
def img(n):
    if n not in _cache: _cache[n]=Image.open(R+n).convert('RGBA')
    return _cache[n]
def with_alpha(im,a):
    if a>=1: return im
    r,g,b,al=im.split(); al=al.point(lambda v:int(v*a+0.5)); return Image.merge('RGBA',(r,g,b,al))
def draw_expr(expr,lids='open',gaze=(0,0),blink=0):
    ctx=Image.new('RGBA',(PW,PH),(0,0,0,0))
    ctx.alpha_composite(img(f'plates/{expr}.png'))
    if expr=='neutral' and lids!='open' and lids in M['eyes']:
        ctx.alpha_composite(img(f'plates/eye_{lids}.png')); openm=f'plates/eye_{lids}_open.png'; iris=M['eyes'][lids]['iris']
    else:
        openm=f'plates/{expr}_open.png'; iris=M['plates'][expr]['iris']
    sz=M['iris']['size']*M['iris']['scale']
    ic=Image.new('RGBA',(PW,PH),(0,0,0,0))
    for k in ['L','R']:
        c=iris.get(k)
        if not c: continue
        x=c[0]+gaze[0]-sz/2-px0; y=c[1]+gaze[1]-sz/2-py0
        # sub-pixel: render at 4x then downsample
        S=4
        big=Image.new('RGBA',(PW*S,PH*S),(0,0,0,0))
        ir=img(f'iris_{k}.png').resize((int(round(sz*S)),int(round(sz*S))),Image.LANCZOS)
        big.alpha_composite(ir,(int(round(x*S)),int(round(y*S))))
        ic.alpha_composite(big.resize((PW,PH),Image.LANCZOS))
    om=img(openm).split()[3]
    r,g,b,a=ic.split()
    from PIL import ImageChops
    a=ImageChops.multiply(a,om)
    ctx.alpha_composite(Image.merge('RGBA',(r,g,b,a)))
    if blink>0.001 and expr!='laugh':
        name=f'plates/closed_{expr}.png' if expr in M['closed'] else 'plates/eye_closed.png'
        ctx.alpha_composite(with_alpha(img(name),min(1,blink)))
    return ctx
def face(expr='neutral',lids='open',gaze=(0,0),blink=0,mouth=None,amt=1,hair=True):
    ctx=draw_expr(expr,lids,gaze,blink)
    if mouth and amt>0.01:
        ctx.alpha_composite(with_alpha(img(f'mouths/{mouth}.png'),amt),(mx0-px0,my0-py0))
    if hair: ctx.alpha_composite(img('hair_front.png'))
    return ctx
def full(**kw):
    b=Image.open(R+M['body']).convert('RGBA')
    b.alpha_composite(face(**kw),(px0,py0))
    return b.convert('RGB')
