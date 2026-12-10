from common import *
from PIL import Image, ImageDraw, ImageFont
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/back/'
try: FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
except Exception: FONT=ImageFont.load_default(); FS=FONT
def lab(im,txt,font=FONT):
    im=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    d.rectangle([0,0,len(txt)*(13 if font is FONT else 9)+12,30 if font is FONT else 22],fill=(255,255,255)); d.text((6,3),txt,fill=(20,20,20),font=font)
    return np.array(im).astype(np.float32)
def full(a,b,name,title):
    A=load(a); B=load(b)
    s=lambda I: cv2.resize(I,(832,1248),interpolation=cv2.INTER_AREA)
    im=np.concatenate([lab(s(A),'v12'),np.full((1248,12,3),255.),lab(s(B),'v13')],1)
    save(im,OUT+name); return OUT+name
BOXES=[('buttocks freckle field',(760,975,1140,1305),1.5),('her-left shoulder / upper arm',(585,425,725,645),2.0),
       ('her-right shoulder / upper arm',(985,425,1105,645),2.0),('nape',(720,690,960,900),1.6),
       ('her-left waist line',(655,800,725,895),3.0),('her-right waist junction',(925,805,1000,905),3.0),
       ('her-left hand',(388,990,492,1240),2.0),('her-right hand',(1135,985,1275,1240),2.0),
       ('knees',(560,1590,1000,1800),1.2),('feet',(560,2280,1000,2445),1.4)]
def details(a,b,name,boxes):
    A=load(a); B=load(b); rows=[]
    for t,(x0,y0,x1,y1),f in boxes:
        r=lambda I: cv2.resize(I[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_NEAREST if f>=2 else cv2.INTER_CUBIC)
        pa=lab(r(A),'v12',FS); pb=lab(r(B),'v13',FS)
        row=np.concatenate([pa,np.full((pa.shape[0],8,3),255.),pb],1)
        hdr=np.full((28,row.shape[1],3),255.); hdr=lab(hdr,t+'  (x %d-%d, y %d-%d)'%(x0,x1,y0,y1),FS)
        rows.append(np.concatenate([hdr,row],0))
    # pack rows into two columns
    W_=max(r.shape[1] for r in rows)
    rows=[np.pad(r,((0,14),(0,W_-r.shape[1]),(0,0)),constant_values=255) for r in rows]
    half=(len(rows)+1)//2
    c1=np.concatenate(rows[:half],0); c2=np.concatenate(rows[half:],0)
    h=max(c1.shape[0],c2.shape[0])
    c1=np.pad(c1,((0,h-c1.shape[0]),(0,0),(0,0)),constant_values=255); c2=np.pad(c2,((0,h-c2.shape[0]),(0,0),(0,0)),constant_values=255)
    save(np.concatenate([c1,np.full((h,20,3),255.),c2],1),OUT+name); return OUT+name
V12C='/home/user/kyoko-agent/taylor/back_v12.png'; V12B='/home/user/kyoko-agent/taylor/bare_v12/back_bare.png'
print(full(V12C,OUT+'clothed_v13.png','compare_clothed_v12_v13.png','clothed'))
print(full(V12B,OUT+'bare_v13.png','compare_bare_v12_v13.png','bare'))
print(details(V12C,OUT+'clothed_v13.png','compare_clothed_details_v12_v13.png',[b for b in BOXES if b[0]!='buttocks freckle field']+[('buttocks / shorts edge',(760,975,1140,1305),1.5)]))
print(details(V12B,OUT+'bare_v13.png','compare_bare_details_v12_v13.png',BOXES))
