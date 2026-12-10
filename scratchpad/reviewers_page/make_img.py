import os, json, hashlib, sys
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]; O=f'{S}/reviewers_page/img'
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def save(im,name,q=85):
    p=f'{O}/{name}'; im=im.convert('RGB')
    clean=Image.new('RGB',im.size); clean.paste(im)   # drops all metadata
    while True:
        clean.save(p,'JPEG',quality=q,optimize=True,progressive=True)
        if os.path.getsize(p)<600*1024 or q<=60: break
        q-=5
    return p,q
def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
man={'folder':O,'files':[]}
# 1 reviewer view
codes=[('P3','L2','T1','Control (current look, fly closed)'),('V7','D8','N5','H1 - bite (face only)'),
       ('K5','S4','B9','H2 - fire (face + stance)'),('Z9','G6','R7','H3 - fire + soft adult cues')]
pw,ph=386,579; gap=10; W=4*pw+5*gap; H=ph+2*gap+62
out=Image.new('RGB',(W,H),(128,128,128)); d=ImageDraw.Draw(out)
f1=ImageFont.truetype(F,15); f2=ImageFont.truetype(FB,16)
srcs=[]
for i,(a,b,c,real) in enumerate(codes):
    src=f'{S}/fire/blind/aj1/{a}.png'; srcs.append(src)
    im=Image.open(src).resize((pw,ph),Image.LANCZOS)
    x=gap+i*(pw+gap); out.paste(im,(x,gap))
    t1=f'aj1 {a}  /  aj2 {b}  /  aj3 {c}'; t2=real
    for t,f,y,col in [(t1,f1,ph+gap+8,(235,235,235)),(t2,f2,ph+gap+32,(255,255,255))]:
        w=d.textlength(t,font=f); d.text((x+(pw-w)/2,y),t,font=f,fill=col)
p,q=save(out,'reviewer_view_fire.jpg')
man['files'].append({'file':'reviewer_view_fire.jpg','sources':srcs,'quality':q,
 'what':'The four full-body images the three blind age judges (aj1, aj2, aj3) looked at, on the same grey (128,128,128) background and same scale they were given. Line 1: the blind code each judge saw for that image. Line 2: what it really was (judges were not told).',
 'note':'Each judge folder held byte-identical copies under different codes (verified by MD5: control 44b23d0e..., H1 f60d17d8..., H2 7cf8efc1..., H3 6076f100...). Judges also had a _half.png of each (same picture at 832x1248).'})
# 2 likeness reference
src=f'{S}/fire/blind/lj/REF.png'; im=Image.open(src); im.thumbnail((10000,900),Image.LANCZOS)
p,q=save(im,'likeness_reference.jpg')
man['files'].append({'file':'likeness_reference.jpg','sources':[src],'quality':q,
 'what':'REF.png from the likeness judge folder (lj): the control image (closed-fly canon front) the likeness judge compared Y3 (H1), M8 (H2) and W2 (H3) against. Byte-identical to aj1/P3.png.'})
# 3 copies
for name,rel,what in [
 ('attitude_lineup.jpg','fire/drive/attitude_lineup.jpg','Labelled lineup CTRL / H1 / H2 / H3 (fire round), unmatted, made for the user; not what the blind judges saw.'),
 ('faces_closeup.jpg','adult_cues/drive/faces_closeup.jpg','Head-and-neck close-up of Current / A / B / C / D from the adult-cues round (labelled, for the user).'),
 ('faces_EFG.jpg','adult_femme/drive/faces_EFG.jpg','Head-and-neck close-up of Control / E / F / G from the adult-femme round (labelled, for the user).'),
 ('chest_before_after.jpg','chest_swell/drive/chest_before_after.jpg','Chest before (flat) and after (slight swell), front and both sides, same crop boxes.'),
 ('control_turnaround.jpg','fly_closed/drive/SHEET_clothed.jpg','The control turnaround sheet: front, his left, back, his right, clothed, fly closed.')]:
    src=f'{S}/{rel}'; im=Image.open(src)
    if im.width>1400: im=im.resize((1400,round(im.height*1400/im.width)),Image.LANCZOS)
    p,q=save(im,name)
    man['files'].append({'file':name,'sources':[src],'quality':q,'what':what})
for e in man['files']:
    p=f"{O}/{e['file']}"; im=Image.open(p); e['size_px']=list(im.size); e['bytes']=os.path.getsize(p)
    e['exif_present']=bool(im.info.get('exif')) or bool(im.getexif())
json.dump(man,open(f'{O}/MANIFEST.json','w'),indent=1)
print(json.dumps(man,indent=1))
