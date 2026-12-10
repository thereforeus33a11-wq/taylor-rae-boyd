import numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
def contour(A,side,y,xr):
    row=A[y]; lum=row.mean(1); sat=row.max(1)-row.min(1); fg=(lum<120)|(sat>40)
    xs=np.nonzero(fg[xr[0]:xr[1]])[0]; return xr[0]+(xs.min() if side=='L' else xs.max())
tiles=[]
for v,side,xr,box in [('hisleft','L',(450,900),(560,500,900,960)),('hisright','R',(780,1250),(800,500,1140,960))]:
    A=load(f'{S}/venice_help/turnaround/final/clothed_{v}.png'); B=load(f'{S}/chest_flat/final/clothed_{v}.png')
    im=Image.fromarray(B.astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(im)
    pa=[(contour(A,side,y,xr),y) for y in range(530,940)]; pb=[(contour(B,side,y,xr),y) for y in range(530,940)]
    d.line(pa,fill=(255,40,40),width=2); d.line(pb,fill=(40,220,40),width=2)
    t=im.crop(box); tiles.append(t)
W=sum(t.width for t in tiles)+10; H=tiles[0].height
c=Image.new('RGB',(W,H),'white'); x=0
for t in tiles: c.paste(t,(x,0)); x+=t.width+10
c.save('profile_overlay_red_before_green_after.png')
