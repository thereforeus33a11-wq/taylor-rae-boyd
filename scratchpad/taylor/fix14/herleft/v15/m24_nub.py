"""clothed: remove the small black nub poking from the forearm front outline into the denim (859-864,1050-1054)"""
from common import *
c=load('w/m23_c.png').astype(np.float32); L=lum(c)
reg=box(858,1050,865,1055)
valid=box(850,1042,866,1064)&~reg&(L>40)&~((xx>=865))
out=harmonic_fill(c,reg,valid,iters=400)
# the outline's own AA column x=864 is part of the line: rebuild it from the rows above/below
for y in range(1050,1055):
    t=(y-1049)/6.0
    out[y,864]=c[1049,864]*(1-t)+c[1055,864]*t
save(out,'w/m24_c.png')
