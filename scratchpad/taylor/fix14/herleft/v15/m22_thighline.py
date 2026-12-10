"""clothed front-thigh outline (680-706,1294-1320) had a different AA/step from the bare one (shared skin): copy the bare pixels"""
from common import *
b=load('w/m21_b.png'); c=load('w/m21_c.png')
c[1294:1320,680:706]=b[1294:1320,680:706]
save(c,'w/m22_c.png')
