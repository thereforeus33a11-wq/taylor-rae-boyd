import numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
for v,box in [('hisleft',(560,560,880,880)),('hisright',(800,540,1100,860))]:
    A=np.asarray(Image.open(O+f'clothed_{v}.png').convert('RGB')).astype(float)
    B=np.asarray(Image.open(F+f'clothed_{v}.png').convert('RGB')).astype(float)
    la=A@[0.299,0.587,0.114]; lb=B@[0.299,0.587,0.114]
    def isbg(X,l): return (l>140)&(np.abs(X[...,0]-X[...,2])<14)&(np.abs(X[...,0]-X[...,1])<14)
    newbg=isbg(B,lb)&~isbg(A,la)
    newbg=cv2.erode(newbg.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    oldbg=isbg(A,la)&isbg(B,lb)
    x0,y0,x1,y1=box
    reg=np.zeros_like(newbg); reg[y0:y1,x0:x1]=True
    nb=newbg&reg; ob=oldbg&reg
    print(v,'rebuilt bg px',nb.sum(),'mean RGB',B[nb].mean(0).round(1),'std L',lb[nb].std().round(2))
    print('   untouched nearby bg mean',B[ob].mean(0).round(1),'std L',lb[ob].std().round(2))
    # high-pass std
    hp=lb-cv2.GaussianBlur(lb,(0,0),3)
    print('   hp std rebuilt',hp[nb].std().round(2),' nearby',hp[ob].std().round(2))
    # contrast-stretched view of bg
    c=lb[y0:y1,x0:x1]; c2=np.clip((c-150)*6,0,255).astype(np.uint8)
    ca=la[y0:y1,x0:x1]; ca2=np.clip((ca-150)*6,0,255).astype(np.uint8)
    im=np.concatenate([ca2,np.full((c.shape[0],8),255,np.uint8),c2],1)
    Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),Image.NEAREST).save(f'{v}_bg6x.png')
print('--- refined')
for v,box in [('hisleft',(560,560,880,880)),('hisright',(800,540,1100,860))]:
    A=np.asarray(Image.open(O+f'clothed_{v}.png').convert('RGB')).astype(float)
    B=np.asarray(Image.open(F+f'clothed_{v}.png').convert('RGB')).astype(float)
    la=A@[0.299,0.587,0.114]; lb=B@[0.299,0.587,0.114]
    def isbg(X,l): return (l>140)&(np.abs(X[...,0]-X[...,2])<14)&(np.abs(X[...,0]-X[...,1])<14)
    k=np.ones((21,21),np.uint8)
    bgB=cv2.erode(isbg(B,lb).astype(np.uint8),k).astype(bool)
    bgA=cv2.erode(isbg(A,la).astype(np.uint8),k).astype(bool)
    x0,y0,x1,y1=box; reg=np.zeros_like(bgB); reg[y0:y1,x0:x1]=True
    nb=bgB&~isbg(A,la)&reg
    # nearby untouched: in a wider box but bg in both and unchanged
    d=np.abs(A-B).max(2)
    reg2=np.zeros_like(bgB); reg2[y0-100:y1+100,x0-200:x1+200]=True
    ob=bgB&bgA&(d==0)&reg2
    for sig in [1.5,3,8]:
        hp=lb-cv2.GaussianBlur(lb,(0,0),sig)
        print(v,f'sigma{sig} hp std rebuilt {hp[nb].std():.2f} (n={nb.sum()})  untouched {hp[ob].std():.2f} (n={ob.sum()})')
