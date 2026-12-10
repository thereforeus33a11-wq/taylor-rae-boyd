import numpy as np, cv2
from PIL import Image
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=T+'/fix16/defs/back/review_r1_quality'
def iso(kind,box,s,name,step=3,freck=True):
    b=np.array(Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB')).astype(np.float32)
    c=np.array(Image.open(f'{T}/fix16/defs/back/{kind}_v16defs.png').convert('RGB')).astype(np.float32)
    x0,y0,x1,y1=box
    outs=[]
    for im in (b,c):
        Lm=(0.299*im[...,0]+0.587*im[...,1]+0.114*im[...,2])[y0:y1,x0:x1]
        # remove freckles/ink by median filter (5px) to see the shading field
        Lf=cv2.medianBlur(Lm.astype(np.uint8),5).astype(np.float32)
        q=np.floor(Lf/step)
        edges=np.zeros_like(q,bool)
        edges[:,1:]|=q[:,1:]!=q[:,:-1]; edges[1:,:]|=q[1:,:]!=q[:-1,:]
        lo,hi=np.percentile(Lf,2),np.percentile(Lf,99.5)
        g=np.clip((Lf-lo)/(hi-lo),0,1)
        rgb=np.stack([g*255,g*230,g*200],-1).astype(np.uint8)
        rgb[edges]=(0,90,255)
        rgb[Lm<80]=(0,0,0)
        outs.append(Image.fromarray(rgb).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST))
    W=outs[0].width*2+10
    o=Image.new('RGB',(W,outs[0].height),(40,40,40)); o.paste(outs[0],(0,0)); o.paste(outs[1],(outs[0].width+10,0))
    o.save(f'{R}/{name}.png'); print(f'{R}/{name}.png',o.size)
iso('bare',(700,1040,840,1250),3,'b16_iso_left_3x')
iso('bare',(822,1040,1005,1250),3,'b17_iso_right_3x')
iso('clothed',(640,1160,1010,1250),2,'c16_iso_folds_2x')
