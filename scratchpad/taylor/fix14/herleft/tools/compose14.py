"""clothed composite: the clothes layer over the v14 skin. Where the skin layer still is the v12 clothed drawing
(garment already drawn there), only opaque layer pixels are used, so partial-alpha layer edges do not add a
second fringe (the dashed ghost under the visor came from this)."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
def compose(Kc):
    Kt=load(F13+'w/Kc_tan.png'); V=load(V12C)
    A=np.load(F13+'w/garmA.npy').astype(np.float32); G=np.load(F13+'w/garmG.npy').astype(np.float32)
    d=np.abs(Kt-V).max(-1)
    ch=cv2.dilate((d>4).astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    Ae=np.where(ch,A,A*(A>0.98))
    return Kc*(1-Ae[...,None])+G*Ae[...,None], Ae
