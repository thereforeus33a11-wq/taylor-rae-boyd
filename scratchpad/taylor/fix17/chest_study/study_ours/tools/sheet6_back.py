import sys
from PIL import Image, ImageDraw
sys.path.insert(0,'tools'); from draw import *
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
BOX=(540,420,1130,720)
ims=[]
for f,t in [('fix14/back/clothed_v14.png','back v14 CLOTHED'),('fix14/back/bare_v14.png','back v14 BARE')]:
    im=Image.open(P+f).convert('RGB').crop(BOX); d=ImageDraw.Draw(im)
    for y,lab,col in [(572,'nipple level (back y 572, fix16 align)',(255,0,255)),(643,'fold level (back y 643)',(0,170,230))]:
        dashed(d,(0,y-BOX[1]),(BOX[2]-BOX[0],y-BOX[1]),col,width=2)
        text(d,(6,y-BOX[1]-18),lab,sz=13,fill=col,bg=(255,255,255))
    ims.append((im,t))
W=Image.new('RGB',(2*(BOX[2]-BOX[0])+30,(BOX[3]-BOX[1])+150),'white'); d=ImageDraw.Draw(W)
text(d,(10,6),'BACK v14, silhouette check at bust level (1x, crop x 540-1130, y 420-720)',sz=18,bold=True)
for i,(im,t) in enumerate(ims):
    text(d,(10+i*(im.width+20),34),t,sz=15,bold=True); W.paste(im,(10+i*(im.width+20),56))
notes=['Torso sides at bust level are hidden by the hair curtain and the arms; the only lines at these levels are the arm contours (x 595-610 / 1067-1077)',
       'and the armpit / arm-torso creases (x 645-687 / 1001-1029). No breast bulge shows past the back silhouette in either file: consistent with our profiles,',
       'where the bust does not even pass the belly line. If the bust is rebuilt fuller (more projection), the back stays unchanged unless the new side bulge',
       'reaches past the lat/arm contour at y 560-650 (it would not at the originals\' 43-70 px projection; the arms cover the sides).']
for j,l in enumerate(notes): text(d,(10,56+im.height+8+j*19),l,sz=13)
W.save('sheet6_back_silhouette_check.png'); print(W.size)
