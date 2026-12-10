import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for kind in ['bare','clothed']:
    rgb=np.array(Image.open(f'{T}/fix14/herright/{kind}_v14.png').convert('RGB')).astype(np.float32)
    L=0.299*rgb[...,0]+0.587*rgb[...,1]+0.114*rgb[...,2]
    x0,y0,x1,y1=690,1080,870,1320
    sub=L[y0:y1,x0:x1]
    thr=float(sys.argv[1]) if len(sys.argv)>1 else 110
    dark=sub<thr
    dark=cv2.morphologyEx(dark.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0
    free=~dark
    lab,n=ndi.label(free,structure=[[0,1,0],[1,1,1],[0,1,0]])
    seeds=[(775,1110),(752,1290),(775,1288),(724,1250),(737,1276),(790,1240)]
    m=np.zeros_like(free)
    for sx,sy in seeds:
        l=lab[sy-y0,sx-x0]
        sz=(lab==l).sum() if l else 0
        print(kind,(sx,sy),'label',l,'size',sz,'L',round(float(sub[sy-y0,sx-x0])))
        if l and sz<40000: m|=lab==l
    full=np.zeros(L.shape,bool); full[y0:y1,x0:x1]=m
    full=ndi.binary_fill_holes(cv2.dilate(full.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0)
    Image.fromarray((full*255).astype(np.uint8)).save(f'work/hand_{kind}.png')
    vis=rgb.copy(); vis[full]=vis[full]*0.5+np.array([0,0,255])*0.5
    Image.fromarray(vis[1080:1320,660:880].astype(np.uint8)).resize((440,480),Image.NEAREST).save(f'work/hand_{kind}_vis.png')
    print(kind,'hand px',full.sum())
