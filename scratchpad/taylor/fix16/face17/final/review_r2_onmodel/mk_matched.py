import math
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/'
V14='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
V15='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/front_face/'
TIOD=109.0
def norm(path, L, R, win, S):
    im=Image.open(path).convert('RGB')
    (x1,y1),(x2,y2)=L,R
    ang=math.degrees(math.atan2(y2-y1,x2-x1))
    iod=math.hypot(x2-x1,y2-y1); sc=TIOD/iod*S
    mx,my=(x1+x2)/2,(y1+y2)/2
    # affine: output (u,v) -> input
    dx0,dy0,dx1,dy1=win
    W=int((dx1-dx0)*S); H=int((dy1-dy0)*S)
    a=math.radians(ang); c,s=math.cos(a),math.sin(a)
    # out pixel (u,v): offset (ox,oy)=((u/S)+dx0, (v/S)+dy0) in target units; in source: rotate by ang, scale by iod/TIOD
    k=iod/TIOD
    # src = M + k*R(ang)*(o)
    A=k*c/S; B=-k*s/S; C=mx+k*(c*dx0 - s*dy0)
    D=k*s/S; E=k*c/S; Fv=my+k*(s*dx0 + c*dy0)
    return im.transform((W,H),Image.AFFINE,(A,B,C,D,E,Fv),resample=Image.BICUBIC)
def label(im,t):
    d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
    except: f=None
    d.rectangle([0,0,im.width,24],fill=(255,255,255)); d.text((4,2),t,fill=(0,0,0),font=f)
    return im
if __name__=='__main__':
    import sys
    S=float(sys.argv[1]); win=tuple(map(float,sys.argv[2].split(','))); out=sys.argv[3]
    which=sys.argv[4].split(',') if len(sys.argv)>4 else ['c','b','7570','682']
    srcs={
     'c':(F+'clothed_v17face.png',(745.0,273.6),(854.0,273.6),'v17face clothed'),
     'b':(F+'bare_v17face.png',(745.0,273.6),(854.0,273.6),'v17face bare'),
     'v14':(V14+'clothed_v14.png',None,None,'v14 clothed'),
     '7570':(U+'7570699c-image.png',(724.3,313.1),(864.5,321.2),'ORIGINAL 7570699c (de-rolled 3.3deg, IOD-matched)'),
     '682':(U+'682ff3a1-image.png',(268.3,354.1),(463.7,388.7),'ORIGINAL 682ff3a1 (de-rolled 10deg, IOD-matched)'),
    }
    ims=[]
    for w in which:
        p,L,R,t=srcs[w]
        ims.append(label(norm(p,L,R,win,S),t))
    W=sum(i.width for i in ims)+8*(len(ims)-1); H=ims[0].height
    sheet=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: sheet.paste(i,(x,0)); x+=i.width+8
    sheet.save(out)
