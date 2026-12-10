import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
def fix_seams(C):
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    skin = ((R > 140) & (R - B > 40)).astype(np.float32)
    C = soften_hseam(C, 958, 590, 1020, half=4, amax=8.0, ok=skin)
    C = soften_hseam(C, 1241, 580, 1035, half=4, amax=8.0, ok=skin)
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    skin = ((R > 140) & (R - B > 40)).astype(np.float32)
    C = soften_vseam(C, 1021, 1158, 1250, half=4, amax=10.0, ok=skin)
    return C
if __name__ == '__main__':
    C = load(sys.argv[1]); save(fix_seams(C), sys.argv[2])
