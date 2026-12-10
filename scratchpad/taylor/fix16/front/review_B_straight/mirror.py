import numpy as np, sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/fix16/front/review_B_straight'
def mir(path,out,x0=620,y0=60,x1=980,y1=440,sc=2):
    a=np.asarray(Image.open(path).convert('RGB')).astype(float)
    sub=a[y0:y1,x0:x1]
    # mirror about x=800: new[x] = a[1600-x]
    xs=np.arange(x0,x1); mx=1600-xs
    m=a[y0:y1][:,mx]
    # ink masks
    def ink(z): return (z.sum(2)/3)<90
    i1=ink(sub); i2=ink(m)
    vis=np.full(sub.shape,255.0)
    g=sub.mean(2,keepdims=True)*0.35+255*0.65
    vis=np.repeat(g,3,2)
    vis[i1&~i2]=[220,30,30]   # only original
    vis[i2&~i1]=[30,90,230]   # only mirror
    vis[i1&i2]=[0,0,0]
    im=Image.fromarray(vis.astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    d=ImageDraw.Draw(im)
    X=(800-x0)*sc; d.line([(X,0),(X,im.height)],fill=(0,200,0))
    for y in range(y0 - y0%20 +20, y1, 20):
        Y=(y-y0)*sc; d.line([(0,Y),(12,Y)],fill=(0,0,0)); d.text((14,Y-5),str(y),fill=(0,0,0))
    for x in range(x0 - x0%20 + 20, x1, 20):
        X2=(x-x0)*sc; d.line([(X2,0),(X2,10)],fill=(0,0,0)); d.text((X2+2,10),str(x),fill=(0,0,0))
    im.save(out)
mir(S+'/fix16/front/B/clothed_v16face.png',R+'/mirror_ink_Bc.png')
mir(S+'/fix16/front/B/bare_v16face.png',R+'/mirror_ink_Bb.png')
mir(S+'/fix14/front/clothed_v14.png',R+'/mirror_ink_v14c.png')
