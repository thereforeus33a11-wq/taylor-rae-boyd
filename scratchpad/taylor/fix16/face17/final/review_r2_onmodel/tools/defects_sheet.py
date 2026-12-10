from PIL import Image, ImageDraw, ImageFont
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/face17/final/'
OUT=F+'review_r2_onmodel/'
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
X0,Y0,X1,Y1=595,0,1025,490; S=2
common=[
 ('D1',(694,240,779,262),(220,0,0),'eyes hooded: crease/lid band flat, 9-10px dark'),
 ('D1',(820,240,905,262),(220,0,0),''),
 ('D2',(712,286,888,335),(200,90,0),'freckles still coarse (p90 7px vs 3px)'),
 ('D3',(858,220,884,240),(150,0,200),'notch outer dash runs into hair line'),
 ('D4',(785,82,809,93),(0,110,220),'ahoge base cut by crown outline'),
 ('D6',(632,250,1010,435),(0,150,80),'hair silhouette lopsided 8-11% (y260,y420)'),
 ('n1',(723,353,733,365),(90,90,90),'blob at lock/jaw join'),
 ('n2',(670,438,682,450),(90,90,90),'loop at collar-tip join'),
 ('n3',(813,93,822,100),(90,90,90),'grey speck'),
 ('n4',(852,300,886,318),(90,90,90),'blush hatching faint, mirrored dir'),
 ('n4',(712,300,746,318),(90,90,90),''),
]
bare_only=[('D5',(788,195,805,209),(0,0,0),'BARE: strand starts as floating stub'),
           ('D5',(708,199,737,233),(0,0,0),'BARE: floating temple strand line')]
for kind in ['clothed','bare']:
    im=Image.open(F+kind+'_v17face.png').convert('RGB').crop((X0,Y0,X1,Y1)).resize(((X1-X0)*S,(Y1-Y0)*S),Image.LANCZOS)
    pad=Image.new('RGB',(im.width+440,im.height),'white'); pad.paste(im,(0,0))
    d=ImageDraw.Draw(pad)
    items=common+(bare_only if kind=='bare' else [])
    ly=10; seen=set()
    for tag,(a,b,c,e),col,txt in items:
        bx=[(a-X0)*S,(b-Y0)*S,(c-X0)*S,(e-Y0)*S]
        d.rectangle(bx,outline=col,width=3 if tag.startswith('D') else 2)
        d.text((bx[0]+2,bx[1]-16 if bx[1]>16 else bx[3]+2),tag,fill=col,font=f)
        if txt and (tag,txt) not in seen:
            d.text((im.width+10,ly),f'{tag}  {txt}',fill=col,font=f); ly+=22; seen.add((tag,txt))
    d.text((im.width+10,ly+10),f'v17face {kind}, x {X0}-{X1}, y {Y0}-{Y1} at 2x',fill=(0,0,0),font=fs)
    d.text((im.width+10,ly+30),'boxes = full-res image coords (see report)',fill=(0,0,0),font=fs)
    d.text((im.width+10,ly+50),'PASS on: M1 square-on (eyes 27/27px, cheeks <=1px),',fill=(0,0,0),font=fs)
    d.text((im.width+10,ly+68),'N1 mouth, visor size/height, lock path, chin/neck,',fill=(0,0,0),font=fs)
    d.text((im.width+10,ly+86),'star, blush colour, freckle band placement',fill=(0,0,0),font=fs)
    pad.save(OUT+f'defects_{kind}_2x.png')
