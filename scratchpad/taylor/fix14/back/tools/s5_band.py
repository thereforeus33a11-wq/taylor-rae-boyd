from common14 import *
C,B=stage_load('s4')
same=np.abs(C-B).max(2)<2
def apply_shared(r,y0,y1,x0,x1):
    assert same[y0:y1,x0:x1].all()
    C[y0:y1,x0:x1]=r[y0:y1,x0:x1]; B[y0:y1,x0:x1]=r[y0:y1,x0:x1]
# her-left calf inner edge
r,old,bnd=smooth_band_edge_auto(C,1900,2070,712,748,'right',deg=3)
print(np.round(old[::10],1)); print(np.round(bnd[::10],1))
apply_shared(r,1890,2080,700,760)
stage_save('s5',C,B)
