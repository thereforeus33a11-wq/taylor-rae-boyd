import sys; sys.path.insert(0,'tools')
from lib import *
from PIL import ImageDraw, ImageFont
def label(img,txt):
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
    except Exception: f=ImageFont.load_default()
    d.rectangle([0,0,10+13*len(txt),32],fill=(30,30,30)); d.text((6,4),txt,fill=(255,255,255),font=f)
    return np.array(im).astype(np.float32)
def make(old,new,out,tag):
    a=load(old); b=load(new)
    x0,x1,y0,y1=480,1110,0,2496
    full=np.concatenate([label(a[y0:y1,x0:x1],'v12 '+tag),np.full((y1-y0,8,3),255.),label(b[y0:y1,x0:x1],'v13 '+tag)],1)
    full=cv2.resize(full,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
    boxes=[('head',(760,120,1010,480)),('chest',(660,420,1010,800)),('hips',(620,900,1030,1320)),('knee',(740,1540,980,1820)),('feet',(660,2240,1110,2420))]
    strips=[]
    for nm,(bx0,by0,bx1,by1) in boxes:
        pa=label(a[by0:by1,bx0:bx1],'v12 '+nm); pb=label(b[by0:by1,bx0:bx1],'v13 '+nm)
        row=np.concatenate([pa,np.full((by1-by0,6,3),255.),pb],1)
        sc=620/row.shape[1]
        strips.append(cv2.resize(row,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA))
        strips.append(np.full((6,620,3),255.))
    col=np.concatenate(strips,0)
    H1=max(full.shape[0],col.shape[0])
    def pad(x):
        return np.concatenate([x,np.full((H1-x.shape[0],x.shape[1],3),235.)],0)
    out_img=np.concatenate([pad(full),np.full((H1,12,3),255.),pad(col)],1)
    save(out_img,out); print(out,out_img.shape)
make('/home/user/kyoko-agent/taylor/herright_v12.png','clothed_v13.png','compare_clothed_v12_v13.png','clothed')
make('/home/user/kyoko-agent/taylor/bare_v12/herright_bare.png','bare_v13.png','compare_bare_v12_v13.png','bare')
