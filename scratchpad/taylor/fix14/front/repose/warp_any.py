"""apply the SAME arm re-pose warp (as used for the clothed image) to any canvas-aligned image of the front view."""
import numpy as np, sys, cv2
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
sys.path.insert(0,RP)
from armwarp import extend, build_corr, warp_arm
def params(side):
    if side=='L':
        cuffA=np.array([486,1025.]); cuffB=np.array([546,1056.])
        E_O=np.array([606.5,840.]); C_O=np.array([516.5,1038.]); k=0.065; y0=625
        C_T=np.array([525.,1061.5]); anc=np.array([[x,y] for y in range(560,612,12) for x in range(600,700,20)],float)
        box=(400,560,760,1140)
    else:
        cuffA=np.array([1122,1079.]); cuffB=np.array([1198,1047.])
        E_O=np.array([1085.75,840.]); C_O=np.array([1157,1062.5]); k=-0.053; y0=615
        C_T=np.array([1127.,1063.]); anc=np.array([[x,y] for y in range(550,606,12) for x in range(1000,1100,20)],float)
        box=(960,560,1260,1140)
    def upper(p,k=k,y0=y0): return p+np.array([k*max(p[1]-y0,0),0])
    return cuffA,cuffB,E_O,C_O,upper,upper(E_O),C_T,anc,box
def warp_side(O, side):
    M=np.load(RP+'gen/M_%s_raw.npy'%side).astype(np.float32)
    cuffA,cuffB,E_O,C_O,upper,E_T,C_T,anc,box=params(side)
    axis=(C_O-E_O)/np.hypot(*(C_O-E_O))
    A_ext,M_ext=extend(O,M,cuffA,cuffB,axis,s=30)
    S,T=build_corr(M_ext,upper,E_O,C_O,E_T,C_T,y_el=840)
    A,Mw,_=warp_arm(A_ext,M_ext,S,T,box,anchors=anc)
    return A,Mw
if __name__=='__main__':
    # self-test: reproduce the clothed result
    from PIL import Image
    O=np.array(Image.open(RP+'in/front_c.png').convert('RGB')).astype(np.float32)
    for s in 'LR':
        A,Mw=warp_side(O,s)
        A0=np.load(RP+'gen/A_%s.npy'%s); M0=np.load(RP+'gen/Mw_%s.npy'%s)
        print(s, np.abs(A-A0).max(), np.abs(Mw-M0).max())
