import numpy as np, sys, json, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from warp import *
def line_side(p, A, B):
    d=B-A; n=np.array([-d[1],d[0]]); n=n/np.hypot(*n)
    if n[1]<0: n=-n
    return (p[...,0]-A[0])*n[0]+(p[...,1]-A[1])*n[1]
def extend(img, M, cuffA, cuffB, axis, s=30, start=-4):
    """synthesize forearm below the cuff line by copying from s px up the axis."""
    H,W=M.shape
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    P=np.stack([xx,yy],-1)
    side=line_side(P,cuffA,cuffB)
    reg=(M>0)&(side>start)
    out=img.copy(); 
    mx=(xx-s*axis[0]).astype(np.float32); my=(yy-s*axis[1]).astype(np.float32)
    src=cv2.remap(img.astype(np.float32),mx,my,cv2.INTER_LINEAR)
    srcM=cv2.remap(M.astype(np.float32),mx,my,cv2.INTER_LINEAR)
    out[reg]=src[reg]
    M2=M.copy(); M2[reg]=srcM[reg]
    # also extend further down (beyond the mask) for 25 px along axis
    reg2=(M==0)&(srcM>0)&(side>start)&(side<s-2)
    out[reg2]=src[reg2]; M2[reg2]=srcM[reg2]
    return out, M2
def frame_map(p, E_O, C_O, E_T, C_T):
    aO=C_O-E_O; LO=np.hypot(*aO); aO=aO/LO; nO=np.array([-aO[1],aO[0]])
    aT=C_T-E_T; LT=np.hypot(*aT); aT=aT/LT; nT=np.array([-aT[1],aT[0]])
    d=p-E_O; u=d@aO; v=d@nO
    return E_T+np.outer(u*(LT/LO),aT)+np.outer(v,nT)
def build_corr(M, upper_rule, E_O, C_O, E_T, C_T, y_el, blend=40, y_top=612, step=8):
    S=[];T=[]
    ys,xs=np.nonzero(M>0.5)
    for y in range(y_top, ys.max()+1, step):
        row=xs[ys==y]
        if len(row)==0: continue
        for x in np.linspace(row.min(),row.max(),5):
            p=np.array([x,y],float)
            tu=upper_rule(p)
            tf=frame_map(p[None],E_O,C_O,E_T,C_T)[0]
            w=np.clip((y-(y_el-blend))/(2*blend),0,1)
            T.append(tu*(1-w)+tf*w); S.append(p)
    return np.array(S),np.array(T)
def warp_arm(img, M, S, T, box, anchors=None, lam=0.5):
    if anchors is not None:
        S=np.vstack([S,anchors]); T=np.vstack([T,anchors])
    model=tps_fit(T,S,lam)
    mx,my=remap_region(img,model,box)
    x0,y0,x1,y1=box
    A=cv2.remap(img.astype(np.float32),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    Mw=cv2.remap(M.astype(np.float32),mx,my,cv2.INTER_LINEAR)
    return A,Mw,(mx,my)
