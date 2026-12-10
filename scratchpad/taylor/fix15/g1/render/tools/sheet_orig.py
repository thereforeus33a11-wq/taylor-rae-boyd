from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
I='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/front/'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
# name, file, navel(x,y), button y, crotch y, chin y, waistband y, note
S=[('ORIGINAL 0d02bfb4 "You sir" (standing)',U+'0d02bfb4-image.jpg',(335,1098),1348,1436,631,1325,'crotch = gusset bottom where the thighs meet'),
   ('ORIGINAL 6df88b20 bike (seated)',U+'6df88b20-image.png',(582,760),918,952,350,904,'crotch = gusset bottom on the saddle'),
   ('RENDER af7a4a11',U+'af7a4a11-image.png',(762,846),1042,1162,401,1019,'crotch = sky-gap apex (denim corners 1178)'),
   ('v14 FRONT (clothed)',I+'clothed_v14clean.png',(800,852),1058,1200,407,1036,'crotch = gusset bottom (bare apex 1176)')]
T=200.0  # navel->button display length
tiles=[]
for name,p,(nx,ny),by,cy,chy,wy,note in S:
    im=Image.open(p).convert('RGB')
    s=T/(by-ny)
    y0=chy-25/s; y1=cy+120/s; hw=260/s
    c=im.crop((int(nx-hw),int(y0),int(nx+hw),int(y1))).resize((int(2*hw*s),int((y1-y0)*s)),Image.LANCZOS)
    d=ImageDraw.Draw(c)
    def Y(y): return (y-int(y0))*s
    for y,lab,col in [(chy,'chin',(120,0,160)),(ny,'navel',(0,120,0)),(wy,'waistband',(200,120,0)),(by,'button',(0,90,220)),(cy,'crotch',(220,0,0))]:
        d.line([(0,Y(y)),(c.width,Y(y))],fill=col,width=2); d.text((4,Y(y)-16),lab,fill=col,font=F)
    r1=(cy-by)/(by-ny); r2=(cy-ny)/(ny-chy)
    o=Image.new('RGB',(c.width,c.height+86),'white'); o.paste(c,(0,48))
    dd=ImageDraw.Draw(o); dd.text((4,2),name,fill='black',font=FB); dd.text((4,22),note,fill=(80,80,80),font=F)
    dd.text((4,c.height+52),f"button->crotch / navel->button = {r1:.2f}",fill='black',font=F)
    dd.text((4,c.height+68),f"navel->crotch / chin->navel (vertical) = {r2:.2f}",fill='black',font=F)
    tiles.append(o)
W=sum(t.width for t in tiles)+15*3; H=max(t.height for t in tiles)
o=Image.new('RGB',(W,H+50),'white'); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+15
d=ImageDraw.Draw(o)
d.text((6,H+6),"All four scaled to the same navel->button length and cut from the chin down. The render (and the v14 front traced from it) puts the crotch about twice as far below the button as the originals do.",fill='black',font=F)
d.text((6,H+24),"Spec canvas (taken from the render): button->crotch / navel->button = 0.71. 'You sir' torso leans ~9-18 deg and her head tilts, so its chin->navel is vertical-only (Euclidean 562 px = 1.37 HH).",fill='black',font=F)
o.save('G1_render_vs_originals_rise.png'); print(o.size)
