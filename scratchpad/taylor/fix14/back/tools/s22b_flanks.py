# s22b (bare only): both outer hip/flank rim bands. Her right flank had a 1-px cream fringe between the band and the
# skin (y 995-1060), her left flank a slightly wavy band/skin edge (y 1000-1100). The band/skin boundary is refitted
# as one smooth curve and repainted with an anti-aliased edge from the band's and the skin's own smooth fields.
# The outline and the band width are kept (within ~1 px). The clothed image has the shorts there; it is unchanged.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s22')
B2,oR,nR=smooth_band_edge_auto(B,978,1088,1000,1076,'right',deg=3,pin=8,soft=0.9)
print('R old',np.round(oR[::8],1)); print('R new',np.round(nR[::8],1))
B3,oL,nL=smooth_band_edge_auto(B2,982,1090,576,652,'left',deg=3,pin=8,soft=0.9)
print('L old',np.round(oL[::8],1)); print('L new',np.round(nL[::8],1))
stage_save('s22b',C,B3)
