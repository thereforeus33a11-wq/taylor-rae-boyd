import sys, glob, os
from PIL import Image, ImageDraw
from geomC import *
BOX=(520,424,1080,797)
kind=sys.argv[1]; out=sys.argv[2]; names=sys.argv[3:]
cx=(620-BOX[0],500-BOX[1],980-BOX[0],690-BOX[1])
S=2
tiles=[('guide',Image.open('work/base_%s.png'%kind).convert('RGB').crop(BOX))]
for n in names: tiles.append((n.replace(kind+'__',''),Image.open('gen/reg/%s.png'%n).convert('RGB')))
w=(cx[2]-cx[0])*S; h=(cx[3]-cx[1])*S
cols=2; rows=(len(tiles)+1)//2
P=Image.new('RGB',(w*cols,(h+16)*rows),'white'); d=ImageDraw.Draw(P)
for i,(t,im) in enumerate(tiles):
  r,c=divmod(i,cols)
  P.paste(im.crop(cx).resize((w,h),Image.LANCZOS),(c*w,r*(h+16)+16)); d.text((c*w+4,r*(h+16)+2),t,fill='black')
P.save(out)
