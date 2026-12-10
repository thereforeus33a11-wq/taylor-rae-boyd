from PIL import Image, ImageDraw
import sys
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
kind=sys.argv[1]; hlo=int(sys.argv[2]); hhi=int(sys.argv[3]); out=sys.argv[4]
# front shifted by the planned -30 foot fix: show front at h_after = h_raw-30
views=[('front',2401+30,(430,1170)),('back',2406,(450,1210)),('herleft',2380,(500,1200))]
tiles=[]
for v,sole,(x0,x1) in views:
    im=Image.open(I+v+'/%s_v14clean.png'%kind).convert('RGB')
    c=im.crop((x0,sole-hhi,x1,sole-hlo))
    d=ImageDraw.Draw(c)
    for h in range((hlo//50)*50,hhi+1,50):
        y=hhi-h
        if y<0 or y>c.height: continue
        d.line([(0,y),(c.width,y)],fill=(255,0,255) if h%100==0 else (0,170,255),width=1)
        d.text((2,y-11),str(h),fill=(160,0,160))
    d.text((60,5),v+(' (h shown = raw-30)' if v=='front' else ''),fill=(0,0,0))
    tiles.append(c)
W=sum(t.width for t in tiles); o=Image.new('RGB',(W,tiles[0].height),'white'); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width
s=1200/o.height if o.height>1200 else 1
o=o.resize((int(o.width*s),int(o.height*s)),Image.LANCZOS); o.save(out); print(o.size)
