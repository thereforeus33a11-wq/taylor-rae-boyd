import numpy as np, cv2, sys, json
from PIL import Image
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
def ld(p): return np.array(Image.open(p).convert('RGB')).astype(np.int32)
def repose_region(kind):
    old=(np.load(RP+'gen/M_L_raw.npy')>0)|(np.load(RP+'gen/M_R_raw.npy')>0)|np.load(RP+'gen/O_oldhands.npy')
    new=np.zeros_like(old)
    if kind=='c':
        for s in 'LR':
            new|=np.load(RP+'gen/hand_a2_%s.npy'%s)>0.05
        A=np.zeros_like(old)
        for s,box in (('L',(400,560,760,1140)),('R',(960,560,1260,1140))):
            x0,y0,x1,y1=box; A[y0:y1,x0:x1]|=np.load(RP+'gen/Mw_%s.npy'%s)>0.05
        new|=A
    else:
        for s in 'LR':
            new|=np.load(RP+'gen/bhand_a_%s.npy'%s)>0.05
            new|=np.load(RP+'gen/armsB_%s_M.npy'%s)>0.05
    R=old|new
    return cv2.dilate(R.astype(np.uint8),np.ones((15,15),np.uint8))>0
def run(kind, v14p, out_prefix):
    v13=ld(S+'fix13/front/%s_v13.png'%('clothed' if kind=='c' else 'bare'))
    v14=ld(v14p)
    R=repose_region(kind)
    d=np.abs(v14-v13).max(-1)
    ch=d>6
    m13=v13.max(-1); m14=v14.max(-1)
    inkloss=(m13<70)&(m14>m13+40)&~R
    lab_src=cv2.dilate((ch&~R).astype(np.uint8),np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(lab_src)
    boxes=[tuple(int(v) for v in st[i,:4]) for i in range(1,n) if st[i,4]>30]
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(cv2.dilate(inkloss.astype(np.uint8),np.ones((5,5),np.uint8)))
    ib=[tuple(int(v) for v in st2[i,:4]) for i in range(1,n2)]
    ov=v14.astype(np.float32)
    ov[ch&~R]=ov[ch&~R]*0.4+np.array([255,0,255])*0.6
    ov[R]=ov[R]*0.75+np.array([0,160,255])*0.25
    ov[inkloss]=np.array([255,255,0])
    Image.fromarray(np.clip(ov,0,255).astype(np.uint8)).resize((848,1264),Image.LANCZOS).save(out_prefix+'_diffmap.png')
    return dict(changed_px_outside_repose=int((ch&~R).sum()), repose_px=int(R.sum()), boxes=boxes, inkloss_px=int(inkloss.sum()), inkloss_boxes=ib)
if __name__=='__main__':
    r=run(sys.argv[1],sys.argv[2],sys.argv[3])
    print(json.dumps(r))
