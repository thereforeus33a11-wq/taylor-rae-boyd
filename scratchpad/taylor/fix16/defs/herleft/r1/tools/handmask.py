"""Hand / forearm mask for herleft (both kinds), from v14 pixels: components of non-dark pixels inside the
hand outline, picked by seeds, filled, dilated. Writes clip/hand_{kind}.png and a visual check."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'
x0,y0,x1,y1=780,960,1000,1330
thr=float(sys.argv[1]) if len(sys.argv)>1 else 110
seeds=[(900,1000),(890,1100),(888,1180),(870,1240),(890,1250),(905,1262),(920,1270),(935,1262),(850,1230),(880,1285),(910,1290),(926,1286)]
for kind in ['bare','clothed']:
    rgb=np.array(Image.open(f'{T}/fix14/herleft/{kind}_v14.png').convert('RGB')).astype(np.float32)
    L=0.299*rgb[...,0]+0.587*rgb[...,1]+0.114*rgb[...,2]
    sub=L[y0:y1,x0:x1]
    dark=sub<thr
    dark=cv2.morphologyEx(dark.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0
    lab,n=ndi.label(~dark,structure=[[0,1,0],[1,1,1],[0,1,0]])
    m=np.zeros_like(dark)
    for sx,sy in seeds:
        l=lab[sy-y0,sx-x0]; sz=int((lab==l).sum()) if l else 0
        print(kind,(sx,sy),'label',l,'size',sz,'L',round(float(sub[sy-y0,sx-x0])))
        if l and sz<30000: m|=lab==l
    # include the hand outline itself: dark pixels adjacent to the hand components
    full=np.zeros(L.shape,bool); full[y0:y1,x0:x1]=m
    full=ndi.binary_fill_holes(full)
    np.save(f'{H}/r1/hand_core_{kind}.npy',full)
    vis=rgb[y0:y1,x0:x1].copy(); mm=full[y0:y1,x0:x1]
    vis[mm]=vis[mm]*0.5+np.array([0,0,255])*0.5
    im=Image.fromarray(vis.astype(np.uint8)).resize(((x1-x0)*2,(y1-y0)*2),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for sx,sy in seeds: d.ellipse([(sx-x0)*2-3,(sy-y0)*2-3,(sx-x0)*2+3,(sy-y0)*2+3],outline=(255,255,0))
    im.save(f'{H}/r1/look/hand_{kind}_vis.png'); print(kind,'hand px',int(full.sum()))
