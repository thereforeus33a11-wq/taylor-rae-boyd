import sys
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]
im=Image.open(S+'/venice_help/turnaround/final/clothed_front.png').convert('RGB')
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def F(p,s): return ImageFont.truetype(p,s)
BG=(236,236,238); INK=(30,30,36); RED=(214,40,60); BLUE=(40,90,200); GREEN=(30,140,70)
W,H=3000,1980
out=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(out)
d.text((60,30),"What still makes him read young at full-body size (why the nudes are on hold)",font=F(FB,52),fill=INK)
# panel 1: full body with head ruler
crown,chin,sole=72,500,2453
sc=1650/2496
body=im.resize((int(1664*sc),int(2496*sc)),Image.LANCZOS)
bx,by=40,170
out.paste(body,(bx,by))
hu=(chin-crown)*sc
def Y(y): return by+(y)*sc
# ruler: head units
rx=bx+int(1664*sc)-60
n=(sole-crown)/(chin-crown)
for i in range(int(n)+1):
    y0=Y(crown)+i*hu; y1=min(Y(crown)+(i+1)*hu,Y(sole))
    col=RED if i%2==0 else (240,120,130)
    d.rectangle([rx,y0,rx+40,y1],fill=col)
    if y1-y0>40: d.text((rx+48,(y0+y1)/2-18),str(i+1),font=F(FB,30),fill=RED)
d.text((rx+40-d.textlength(f"{n:.1f} heads tall",font=F(FB,34))-10,Y(sole)+10),f"{n:.1f} heads tall",font=F(FB,34),fill=RED)
# adult guide ruler 7 heads
gx=rx+110; gu=(Y(sole)-Y(crown))/7
for i in range(7):
    y0=Y(crown)+i*gu
    d.rectangle([gx,y0,gx+40,y0+gu],fill=BLUE if i%2==0 else (120,150,220))
d.text((gx-10,Y(sole)+12),"typical adult: 7",font=F(FB,30),fill=BLUE)
# head-size callout on body
d.rectangle([bx+int(560*sc),Y(crown),bx+int(1120*sc),Y(chin)],outline=RED,width=4)
d.text((bx+int(1120*sc)+8,Y(crown)+10),"1",font=F(FB,44),fill=RED)
# other body callouts: shoulder flush, elbows/knees flush, narrow shoulders
def tag(x,y,t,col=RED,r=26):
    X=bx+x*sc; Yy=Y(y)
    d.ellipse([X-r,Yy-r,X+r,Yy+r],outline=col,width=4)
    d.text((X+r+4,Yy-r),t,font=F(FB,38),fill=col)
tag(690,585,"5"); tag(632,840,"5"); tag(665,1625,"5")
d.line([bx+640*sc,Y(560),bx+1030*sc,Y(560)],fill=RED,width=4); d.text((bx+1040*sc,Y(560)-24),"7",font=F(FB,40),fill=RED)
# panel 2: head close-up with callouts
hc=im.crop((612,140,1052,580)).resize((880,880),Image.LANCZOS)
hx,hy=1300,170
out.paste(hc,(hx,hy))
k=2.0
def H2(x,y): return hx+(x-612)*k, hy+(y-140)*k
def ring(x,y,r,t,col=RED,dx=1):
    X,Yy=H2(x,y); d.ellipse([X-r,Yy-r,X+r,Yy+r],outline=col,width=5)
    d.text((X+(r+6 if dx>0 else -r-40),Yy-r-6),t,font=F(FB,40),fill=col)
ring(772,384,46,"2",dx=-1); ring(906,366,46,"2")
ring(842,460,30,"4")
ring(834,488,24,"3",dx=-1)
ring(756,438,40,"5",dx=-1); ring(926,430,40,"5")
ring(862,516,14,"6")
# legend
lx,ly=2230,190
items=[
 ("1","Head is big for the body","About 5.6 heads tall. Adults are usually drawn 6.5-7.5 heads. At 5'2\" this is the strongest 'kid' cue when you see the whole figure. (Biggest one.)"),
 ("2","Big round eyes, large irises","Lovely close up, but at full size they push the face toward 'young'."),
 ("3","Short lower face, small pointed chin","Nose-to-chin is short and the jaw comes to a small point: a doll-like face shape."),
 ("4","The pout","Pushed-forward lips read coy/childish at a glance."),
 ("5","Heavy pink blush","On cheeks and nose, and the pink flush on shoulders, elbows, hands and knees."),
 ("6","Thin neck, no Adam's apple","Nothing at the throat says 'grown man'."),
 ("7","Narrow shoulders, petite frame","Shoulders barely wider than the head-and-hair mass."),
]
y=ly
for n_,t,desc in items:
    d.ellipse([lx,y,lx+52,y+52],fill=RED); d.text((lx+15,y+4),n_,font=F(FB,36),fill=(255,255,255))
    d.text((lx+70,y+2),t,font=F(FB,32),fill=INK)
    # wrap desc
    words=desc.split(); line=''; yy=y+44
    for w in words:
        if d.textlength(line+' '+w,font=F(FR,24))>680: d.text((lx+70,yy),line.strip(),font=F(FR,24),fill=INK); yy+=30; line=w
        else: line+=' '+w
    d.text((lx+70,yy),line.strip(),font=F(FR,24),fill=INK); y=yy+52
y+=10
d.text((lx,y),"Not a problem (reviewers agree):",font=F(FB,30),fill=GREEN); y+=44
for s in ["Femboy styling, anime style, hair, piercings, outfit","Close up, the face reads early 20s","Hips, butt and legs read adult","The flat/soft chest"]:
    d.text((lx+10,y),"✓ "+s,font=F(FR,26),fill=GREEN); y+=36
d.text((60,H-58),"Every reviewer so far has named the same things. Numbers 1, 2, 3 and 5 come up the most. The adult-cues study tests fixing them from the lightest change up, and you pick.",font=F(FR,30),fill=INK)
out.save(S+'/why_nudes/why_nudes_on_hold.png')
small=out.copy(); small.thumbnail((2400,2400)); small.save(S+'/why_nudes/why_nudes_on_hold.jpg',quality=88)
print(out.size, n)
