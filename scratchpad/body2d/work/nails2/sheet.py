import numpy as np, sys
from PIL import Image
sys.path.insert(0,'../../tools')
import ulib
L=ulib.Layers()
tag=sys.argv[1]
for side,BOX in (('R',(216,1136,340,1296)),('L',(1333,1136,1456,1296))):
    on,_=ulib.composite(L,L.built(),box=BOX)
    new=np.load(f'{tag}/{side}/off_crop.npy')
    S=10
    th = (0,0,40,20) if side=='R' else (84,0,124,22)
    tp = (35,115,124,160) if side=='R' else (0,115,90,160)
    rows=[]
    for r in (th,tp):
        ims=[ulib.up(x[r[1]:r[3],r[0]:r[2]],S) for x in (on,new)]
        rows.append(ims)
    W=max(r[0].size[0] for r in rows)
    H=sum(r[0].size[1] for r in rows)
    sh=Image.new('RGB',(2*W+8,H+8),(40,40,40))
    y=0
    for r in rows:
        sh.paste(r[0],(0,y)); sh.paste(r[1],(W+8,y)); y+=r[0].size[1]+8
    sh.save(f'{tag}_{side}.png')
    # 1x and 2x of whole hand (dressed | off)
    ims=[ulib.up(x,2,nearest=False) for x in (on,new)]
    w,h=ims[0].size
    sh=Image.new('RGB',(2*w+8,h),(40,40,40)); sh.paste(ims[0],(0,0)); sh.paste(ims[1],(w+8,0)); sh.save(f'{tag}_{side}_2x.png')
