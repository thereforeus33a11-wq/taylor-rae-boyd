import sys
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); sc=float(sys.argv[3]); step=int(sys.argv[4]) if len(sys.argv)>4 else 100
d=ImageDraw.Draw(im)
for x in range(0,im.width,step): d.line([(x,0),(x,im.height)],fill=(0,160,255) if x%500 else (255,0,255),width=1)
for y in range(0,im.height,step): d.line([(0,y),(im.width,y)],fill=(0,160,255) if y%500 else (255,0,255),width=1)
for x in range(0,im.width,step):
  for y in range(0,im.height,step*2): d.text((x+2,y+2),f'{x},{y}',fill=(0,0,160))
im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS); im.save(sys.argv[2])
