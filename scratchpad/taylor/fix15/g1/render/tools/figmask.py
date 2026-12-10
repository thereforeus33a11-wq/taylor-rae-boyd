import numpy as np, cv2, os
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/front/'
P={'af7':U+'af7a4a11-image.png','fb':I+'bare_v14clean.png','fc':I+'clothed_v14clean.png','2ce':U+'2ce65b02-image.png'}
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/render/masks/'
def figmask(k):
    f=OUT+k+'.png'
    if os.path.exists(f): return cv2.imread(f,0)>0
    a=cv2.imread(P[k]); h,w=a.shape[:2]
    b=cv2.GaussianBlur(a,(3,3),0)
    m=np.zeros((h+2,w+2),np.uint8)
    seeds=[(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,h-1),(5,h//2),(w-6,h//2),(w//2,0)]
    for s in seeds:
        if m[s[1]+1,s[0]+1]==0:
            cv2.floodFill(b,m,s,(0,0,0),(6,6,6),(6,6,6),4|cv2.FLOODFILL_MASK_ONLY|(255<<8))
    bg=m[1:-1,1:-1]>0
    # light halo pixels adjacent to bg (v14 outer glow): treat as bg if bright and bluish/neutral
    A=a.astype(int); B,G,R=A[...,0],A[...,1],A[...,2]
    L=0.299*R+0.587*G+0.114*B
    halo=(L>185)&(B>=R-5)
    for _ in range(12):
        grow=cv2.dilate(bg.astype(np.uint8),np.ones((3,3),np.uint8))>0
        nb=grow&halo&~bg
        if not nb.any(): break
        bg|=nb
    fig=~bg
    os.makedirs(OUT,exist_ok=True); cv2.imwrite(f,(fig*255).astype(np.uint8))
    return fig
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        f=OUT+k+'.png'
        if os.path.exists(f): os.remove(f)
        m=figmask(k); print(k,m.mean())
