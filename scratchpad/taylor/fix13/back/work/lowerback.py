"""Clean Q's lower back: remove smudgy lumbar strokes and the cleft-top triangle, draw clean sacral dimples, spine groove and cleft top."""
from common import *
from strokes import tapered_stroke, draw
Q=load('Qa.png')
l=Q.mean(2)
Rm=poly([(735,870),(935,870),(940,1040),(730,1040)])
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
bh=cv2.morphologyEx(l,cv2.MORPH_CLOSE,k)-l
# hair/ink of hair tips excluded: keep pixels that are hair-coloured or very dark ink near hair
hair=np.array(Image.open('hairreg.png'))>0
hair=cv2.dilate(hair.astype(np.uint8),np.ones((7,7),np.uint8))>0
st=(bh>5)&Rm&~hair
st=cv2.dilate(st.astype(np.uint8),np.ones((3,3),np.uint8))>0
st|=poly([(868,918),(888,918),(888,950),(868,950)])&~hair
st|=poly([(800,996),(856,996),(838,1046),(818,1046)])&~hair
Qi=cv2.inpaint(np.clip(Q,0,255).astype(np.uint8),st.astype(np.uint8),6,cv2.INPAINT_TELEA).astype(np.float32)
# smooth the inpainted area a bit (Telea streaks)
bl=cv2.GaussianBlur(Qi,(0,0),2.0)
ws=feather(st,1.5)[...,None]
Qi=Qi*(1-ws)+bl*ws
BROWN=(70,34,24)
# cleft top: tapered from the solid cleft line up to a point
a=tapered_stroke([(830,1052),(828,1040),(827,1028),(826,1016)],2.6,0.2)
Qi=draw(Qi,a,BROWN,0.9)
# sacral dimples: short soft curved strokes
for pts in ([(779,962),(781,971),(786,979),(792,983)],[(883,962),(881,971),(876,979),(870,983)]):
    a=tapered_stroke(pts,0.2,0.2,wmid=2.0)
    a=cv2.GaussianBlur(a,(0,0),0.5)
    Qi=draw(Qi,a,BROWN,0.38)
# soft dimple shadow
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
for cx in (786.,876.):
    g=np.exp(-0.5*(((xx-cx)/6.0)**2+((yy-975)/9.0)**2))
    Qi=Qi*(1-0.07*g[...,None])
# spine groove: very soft
gs=np.exp(-0.5*((xx-829.5)/3.2)**2)*np.clip((yy-895)/15,0,1)*np.clip((985-yy)/30,0,1)
Qi=Qi*(1-0.07*gs[...,None])
save(Qi,'Qa2.png')
Image.fromarray((st*255).astype(np.uint8)).save('lb_strokes.png')
print('stroke px',st.sum())
