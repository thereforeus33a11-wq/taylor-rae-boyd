import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality/tools')
from sheet import img, font
from PIL import Image, ImageDraw
J='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/judge_quality'
# 1) quality lineup: rows of crops, columns v14 A B C
rows=[('eyes 3x',(695,236,905,300),3),('her-left brow notch 4x',(810,215,895,250),4),('freckles R 4x',(810,280,905,340),4),
      ('visor L end 3x',(655,150,760,235),3),('chin+neck 3x',(740,375,860,470),3)]
for suffix,keys in [('clothed',['v14','A','B','C']),('bare',['v14b','Ab','Bb','Cb'])]:
    tiles=[]
    for name,box,sc in rows:
        x0,y0,x1,y1=box; w=(x1-x0)*sc; h=(y1-y0)*sc
        tiles.append([(name,k,img(k).crop(box).resize((w,h),Image.NEAREST)) for k in keys])
    W=max(sum(t[2].width+8 for t in r)+8 for r in tiles); H=sum(r[0][2].height+26 for r in tiles)+8
    sh=Image.new('RGB',(W,H),(30,30,30)); d=ImageDraw.Draw(sh); Y=4
    for r in tiles:
        X=8
        for name,k,im in r:
            d.text((X,Y+2),f'{k}  {name}',fill=(255,255,0),font=font(15)); sh.paste(im,(X,Y+22)); X+=im.width+8
        Y+=r[0][2].height+26
    sh.save(f'{J}/QUALITY_lineup_{suffix}.png'); print(suffix, sh.size)
# 2) A defects annotated (2x), clothed and bare
D=[('1 neck: soft wavy r1 edges, ghost V, grey jaw-corner smudges',(756,386,848,452),(255,0,0)),
   ('2 soft r1 socket above her-R eye',(713,243,775,256),(255,128,0)),
   ('3 soft r1 lid patch under her-L brow',(820,244,884,257),(255,128,0)),
   ('4 hair-edge line crosses liner wing',(883,236,891,292),(255,0,255)),
   ('5 right silhouette corner',(950,240,970,272),(0,255,255)),
   ('6 kept r1 strand lines stair-step',(600,300,690,440),(255,255,0)),
   ('7 light + tint specks (e.g.)',(841,327,850,336),(0,255,0)),
   ('8 grey chip at hair bottom R',(1000,430,1014,441),(0,128,255)),
   ('9 collar jog',(660,442,672,458),(0,128,255))]
DB=D+[('B1 flag-shaped forehead window top',(752,176,792,202),(255,0,128)),
      ('B2 blotchy posterised skin in windows',(722,198,800,256),(255,0,128))]
box=(570,60,1035,480)
for k,defs,name in [('A',D,'clothed'),('Ab',DB,'bare')]:
    x0,y0,x1,y1=box; sc=2
    im=img(k).crop(box).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    pan=Image.new('RGB',(im.width+520,im.height),(30,30,30)); pan.paste(im,(0,0)); d=ImageDraw.Draw(pan)
    for i,(lab,(a,b,c,e),col) in enumerate(defs):
        d.rectangle([(a-x0)*sc-2,(b-y0)*sc-2,(c-x0)*sc+2,(e-y0)*sc+2],outline=col,width=2)
        d.text(((a-x0)*sc,(b-y0)*sc-16),lab.split()[0],fill=col,font=font(14))
        d.text((im.width+10,10+i*40),f'{lab}\n  box {(a,b,c,e)}',fill=col,font=font(13))
    pan.save(f'{J}/A_defects_{name}_2x.png'); print(name,pan.size)
