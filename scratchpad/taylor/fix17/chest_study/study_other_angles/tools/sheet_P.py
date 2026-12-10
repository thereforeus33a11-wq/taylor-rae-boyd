import sys, json; sys.path.insert(0,'.')
import numpy as np
from PIL import Image, ImageDraw
from draw import *
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_other_angles/'
def thumb(src,scale,boxes,title):
    im=Image.open(U+src).convert('RGB'); w,h=im.size
    t=im.resize((int(w*scale),int(h*scale)),Image.LANCZOS); d=ImageDraw.Draw(t,'RGBA')
    for (x0,y0,x1,y1),col,lab in boxes:
        X0,Y0,X1,Y1=[int(v*scale) for v in (x0,y0,x1,y1)]
        d.rectangle([X0,Y0,X1,Y1],outline=col,width=4)
        txt(d,(X0+6,Y0+6),lab,17,fill=col,bold=True)
    H=header(t.width,title,size=19)
    return stack([H,t])
G=(60,255,90); C=(0,230,255); Y=(255,230,0); M=(255,80,255); Rr=(255,90,90)
t1=thumb('33a7fbe2-image.jpg',0.56,[((0,0,455,455),G,'R: = 12798f63'),((458,0,828,420),Rr,'face only'),((8,425,822,745),C,'S: = 7570699c'),((0,750,575,1455),Y,'B: = 6df88b20 main'),((585,790,828,1455),Rr,'belly / face')],
   ['33a7fbe2 page (828x1455)','and its 4 re-uploads (same md5)','Low-res copy of 3 chest drawings'])
t2=thumb('f0e82b9e-image.png',0.19,[((0,0,1250,1150),Rr,'no chest'),((1270,0,2459,1150),Rr,'no chest'),((0,1180,1230,2500),Rr,'chest hidden'),((1260,1180,2459,2500),Rr,'no chest'),((0,2510,2459,4322),M,'A: = 58a6821a (x1.554, smoothed)')],
   ['f0e82b9e page (2459x4322)','and 3 re-uploads (same md5)','Only chest panel = A, upscaled + smoothed'])
t3=thumb('05b4bed0-image.png',0.30,[((930,80,1584,1060),G,'TR = 0d02bfb4'),((0,0,920,670),Rr,'no chest'),((0,1080,1584,1880),Rr,'no chest'),((0,1900,1584,2816),Rr,'no chest')],
   ['05b4bed0 page (1584x2816)','textless variant page; TR bust','= 9a2d88df TR, smoothed, other face'])
row1=hstack([t1,t2,t3],gap=12)
# HH check on the page shrug panel
c=Crop('33a7fbe2-image.jpg',(270,360,570,750),2)
crown=(420,371); chin=(408,586); eL=(375.2,496.9); eR=(448.4,500.8); nR=(441,701); nL=(327,698)
for p,col in [(crown,Y),(chin,Y),(eL,C),(eR,C),(nR,G),(nL,(150,255,150))]: c.dot(p,6,fill=col)
c.line([crown,chin],(255,230,0,255),3)
c.line([(eL[0]-10,eL[1]),(eR[0]+10,eR[1])],(0,230,255,255),2,dash=6)
c.text(crown,'crown (420,371): hair outline, no ahoge',16,anchor='la',off=(14,-4))
c.text(chin,'chin (408,586)',16,anchor='la',off=(14,0))
c.text(eR,'iris centroids',16,anchor='la',off=(14,0))
c.text(nR,'R nipple bump (441,701)',16,anchor='la',off=(10,-24))
c.text(nL,'L nipple (est., under hair)',16,anchor='la',off=(-40,22))
hh=header(c.im.width,['HH check, 33a7fbe2 shrug panel (2x)','crown-chin 215 page px; eye-chin 87.2/0.42 = 208',
  'Page = 0.5205 x 7570699c (NCC 0.956) = 0.5225 x 6df88b20','=> HH in 7570699c / S px = 400-414 (mean 405)','3/4 group measured 410 on 7570699c: agrees.','Near-front used S HH 380 (est.): S numbers @333 drop 7 %.'],size=19)
hhs=stack([hh,c.im])
# bump comparison
bc=Image.open('../work/A_vs_f0e_bumps.png').convert('RGB')
bc=bc.resize((560,567),Image.LANCZOS)
bh=header(560,['Same bumps: 58a6821a (top, 8x)','vs f0e82b9e (bottom, 8x/1.554)','f0e is a smoothed upscale: ink arcs','lost, colour fringes. Use 58a6821a.'],size=19)
bcs=stack([bh,bc])
# registration table
rows=[('copy','original drawing','scale (copy = s x best)','NCC'),
('33a7fbe2 top-left','12798f63 (R)','0.5225','0.882'),
('33a7fbe2 middle','7570699c (S / 3q-B)','0.5205','0.956'),
('6df88b20 top strip','7570699c y+667','1.000 (pixel identical)','0.997'),
('33a7fbe2 bike','6df88b20 main (B)','0.522','0.955'),
('f0e82b9e sitting','58a6821a (A)','58a = 0.6435 x f0e','0.951'),
('05b4bed0 top-right','0d02bfb4 = 9a2d88df TR','0.649','0.964'),
('12798f63 / 24536e9f / c3531d4f','-','md5 identical','-')]
tim=Image.new('RGB',(1784,40+34*len(rows)),(20,20,20)); d=ImageDraw.Draw(tim)
d.text((10,8),'Registration (cv2 matchTemplate, normalised cross-correlation)',font=F(19,True),fill=(255,255,255))
cx=[10,420,820,1300]
for i,r in enumerate(rows):
    for j,v in enumerate(r):
        d.text((cx[j],44+34*i),v,font=F(16,i==0),fill=(255,255,255) if i else (255,230,0))
note=header(600,['Independent chest drawings in all originals: 5',
 'A 58a6821a, B 6df88b20,','S 7570699c, TR 9a2d88df,','R 12798f63.','This group adds only R','as new evidence, plus the','HH check for S (left).'],size=19)
row2=hstack([hhs,bcs,note],gap=12)
top=header(max(row1.width,row2.width),['Provenance: which chest panels in "other originals" are the same drawing (so no evidence is counted twice)'],size=23)
out=stack([top,row1,row2,tim],gap=12)
out.save(OUT+'sheet_P_provenance_and_HH_check.png'); print(out.size, row1.size, row2.size)
