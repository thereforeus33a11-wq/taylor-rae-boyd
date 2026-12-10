import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality/tools')
import numpy as np, cv2
from PIL import Image, ImageDraw
from sheet import SRC, font
from scipy import ndimage as ndi
J='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality'
M=np.asarray(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/measure/allowed_mask.png').convert('L'))>127
box=(570,60,1035,480)
def maps(k):
    a=np.asarray(Image.open(SRC[k]).convert('RGB')).astype(float)
    Y=a@[0.299,0.587,0.114]
    gx=cv2.Sobel(Y,cv2.CV_64F,1,0,ksize=3)/8; gy=cv2.Sobel(Y,cv2.CV_64F,0,1,ksize=3)/8
    g=np.hypot(gx,gy)
    strong=cv2.dilate((g>22).astype(np.uint8),np.ones((5,5),np.uint8))>0
    soft=(g>=2.5)&(g<12)&~strong
    # 'grey ink': mid-dark neutral pixels (luma 40-110, low sat) not adjacent to black core -> smudge/grey line
    mx=a.max(-1); mn=a.min(-1); sat=(mx-mn)/np.maximum(mx,1)
    core=cv2.dilate((Y<45).astype(np.uint8),np.ones((3,3),np.uint8))>0
    grey=(Y>45)&(Y<120)&(sat<0.35)&~core
    return a,soft,grey
out=[]
keys=sys.argv[1].split(',')
x0,y0,x1,y1=box
for k in keys:
    a,soft,grey=maps(k)
    c=a[y0:y1,x0:x1].copy()
    base=(c@[0.299,0.587,0.114])[...,None]*np.ones(3)*0.55+80
    s=soft[y0:y1,x0:x1]; gr=grey[y0:y1,x0:x1]
    base[s]=[255,60,60]; base[gr]=[40,120,255]
    im=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).resize(((x1-x0)*2,(y1-y0)*2),Image.NEAREST)
    d=ImageDraw.Draw(im); d.text((4,4),f'{k} red=soft-gradient (no hard edge), blue=grey mid-dark smudge',fill=(255,255,0),font=font(14))
    out.append(im)
    m=M[y0:y1,x0:x1]
    print(k,'soft px in mask',int(s[m].sum()),'grey px',int(gr[m].sum()))
W=sum(i.width for i in out)+6*(len(out)+1); H=out[0].height+12
sh=Image.new('RGB',(W,H),(30,30,30)); X=6
for i in out: sh.paste(i,(X,6)); X+=i.width+6
sh.save(J+'/'+sys.argv[2]); print(sys.argv[2],sh.size)
