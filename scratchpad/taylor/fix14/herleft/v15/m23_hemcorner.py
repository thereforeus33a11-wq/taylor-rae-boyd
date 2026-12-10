"""clothed back-sleeve hem corner: below the hem the arm outline thickened and left a stepped white wedge;
take the shared-skin pixels below the hem from the bare image and close the hem's bottom ink onto the outline"""
from common import *
from tools15 import draw_stroke
b=load('w/m22_b.png').astype(np.float32); c=load('w/m22_c.png').astype(np.float32)
# hem bottom line (centre of the ink) measured at x 936..946
P=np.array([(934.0,568.6),(940.0,572.5),(944.0,574.8),(948.0,577.8),(952.0,580.2),(956.0,582.6)])
hl=np.interp(xx,P[:,0],P[:,1])
reg=box(943,574,958,588)&(yy>hl+1.7)
out=c.copy(); out[reg]=b[reg]
out=draw_stroke(out,[(942,573.7),(944,574.8),(948,577.8),(952.6,580.5)],lambda t:1.35,lambda t:INK)
save(out,'w/m23_c.png')
