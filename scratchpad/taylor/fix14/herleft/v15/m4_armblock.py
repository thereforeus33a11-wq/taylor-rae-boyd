from common import *
b=load('w/m3_b.png'); c=load('w/m3_c.png')
reg=box(843,644,853,666)&(lum(c)>60)&(lum(b)>60)
c[reg]=b[reg]; print('px',int(reg.sum()))
save(c,'w/m4_c.png'); save(b,'w/m4_b.png')
