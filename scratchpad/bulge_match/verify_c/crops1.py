import numpy as np
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def L(p): return Image.open(p).convert('RGB')
ol=L(R+'fly_closed/final/clothed_hisleft.png'); nl=L(R+'bulge_match/final/clothed_hisleft.png')
orr=L(R+'fly_closed/final/clothed_hisright.png'); nr=L(R+'bulge_match/final/clothed_hisright.png')
from PIL import ImageOps
mir=lambda im: ImageOps.mirror(im)
# crotch: his-left before | after | his-right mirrored shifted -5 (x+5)
b=(600,1140,760,1340)
def crop_m(im,b,dx=0): # crop mirrored image with source x+dx
    m=mir(im); return m.crop((b[0]+dx,b[1],b[2]+dx,b[3]))
tiles=[ol.crop(b), nl.crop(b), crop_m(orr,b,5)]
W=b[2]-b[0]; H=b[3]-b[1]; s=3
out=Image.new('RGB',(W*s*3+20,H*s),(255,255,255))
for i,t in enumerate(tiles): out.paste(t.resize((W*s,H*s),Image.NEAREST),(i*(W*s+10),0))
out.save('crotch_before_after_hr.png')
# arm: his-left | his-right new mirrored (dx: hr_m(x_m)=hl(x_m-2) so crop hr_m at b+2) | his-right old mirrored
b=(640,780,1000,1500)
tiles=[ol.crop(b), crop_m(nr,b,2), crop_m(orr,b,2)]
W=b[2]-b[0]; H=b[3]-b[1]; s=1
out=Image.new('RGB',(W*s*3+20,H*s),(255,255,255))
for i,t in enumerate(tiles): out.paste(t.resize((W*s,H*s)),(i*(W*s+10),0))
out.save('arm_triplet.png')
