import numpy as np, cv2, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
from lib import curve_field, catmull, stroke_cov, nc_fill, dil, INK
def reline_over(C, behind, pts, side_in, box, w=4.6, deep=(6,16), ramp=10, ss=4, region=None):
    """redraw a contour of a body part in front: pixels on the part's side (side_in sign of signed distance)
    within deep[0]..: repainted with part interior fill; pixels on the far side taken from `behind`;
    new ink stroke along pts. box limits work. ramp: blend at the curve ends (in px along y)."""
    H,W=C.shape[:2]
    x0,y0,x1,y1=box
    sd,tp,Lt=curve_field(pts,box,ss=1); sd=sd*side_in
    SD=np.full((H,W),-999.,np.float32); SD[y0:y1,x0:x1]=sd
    TP=np.full((H,W),-1.,np.float32); TP[y0:y1,x0:x1]=tp
    inside=(SD>0)
    src=(SD>deep[0])&(SD<deep[1])
    fillin=nc_fill(C,~src,valid=src)
    out=C.copy()
    a_in=((SD>-1)&(SD<deep[0]+1))
    out[a_in]=fillin[a_in]
    far=(SD<=0)&(SD>-12)
    out[far]=behind[far]
    # AA blend at boundary between interior fill and behind: handled by ink stroke on top
    cov=stroke_cov((H,W),[tuple(p) for p in pts],lambda t: np.full_like(t,w),ss=ss)
    out=out*(1-cov[...,None])+INK*cov[...,None]
    # end ramps along the curve
    Lr=ramp/max(Lt,1)
    wgt=np.clip(np.minimum(TP,1-TP)/Lr,0,1)*(np.abs(SD)<deep[1]+2)
    if region is not None: wgt*=region
    return C*(1-wgt[...,None])+out*wgt[...,None]
