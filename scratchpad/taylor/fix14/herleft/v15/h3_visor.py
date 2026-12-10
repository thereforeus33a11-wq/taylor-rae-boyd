"""her-right clothed, under the visor: (1) one boundary between face and lock (the old face-hair line and the light
sliver beside the lock's left line become forehead skin, row by row so the face's own shadow edge is kept),
(2) the lock's left line joins the brim, (3) the stray tick inside the shadow goes, (4) the flat shadow block gets a
curved, soft edge"""
from common import *
from visor_shadow import soften
HO='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/v15/w/'
im=load(HO+'h2_c.png').astype(np.float32); L=lum(im)
out=im.copy()
R,B=im[...,0],im[...,2]
for y in range(214,238):
    xs=[x for x in range(905,924) if L[y,x]>100 and R[y,x]-B[y,x]>50]
    yy2=y
    while len(xs)<2:
        yy2+=1; xs=[x for x in range(905,924) if L[yy2,x]>100 and R[yy2,x]-B[yy2,x]>50]
    skin=np.median(im[yy2,xs],0)
    out[y,924:930]=skin
    out[y,922]=im[y,922]*0.6+skin*0.4; out[y,923]=im[y,923]*0.25+skin*0.75
    out[y,930]=skin*0.5+np.array(INK)*0.5
# lock left line reaches the brim line
for y in range(211,215):
    out[y,931]=INK; out[y,932]=INK; out[y,930]=out[y,930]*0.5+np.array(INK)*0.5; out[y,933]=out[y,933]*0.6+np.array(INK)*0.4
# stray tick (950-954, 209-216) -> shadowed hair from the neighbours on the same rows
for y in range(209,217):
    for x in range(950,955):
        if lum(out[y:y+1,x:x+1])[0,0]<140:
            out[y,x]=(out[y,948]+out[y,956])/2
ye=lambda x: 230.0+2.4*np.sin(np.pi*(x-933)/26.0)+0.6*np.sin(x*1.3)
out=soften(out,range(934,959),212,(222,238),ye,w=0.9)
save(out,HO+'h3_c.png')
