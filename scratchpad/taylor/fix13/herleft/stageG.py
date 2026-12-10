import sys; sys.path.insert(0,'tools')
from lib import *
G=load("w/Gm.png"); out=G.copy(); yy,xx=np.mgrid[0:H,0:W]
BG=np.array([201,201,201],np.float32); RIM=np.array([200,192,198],np.float32)
# ---- mons contour + tuft removal ----
cpts=[(679.2,1088),(680.3,1100),(681.6,1114),(683.4,1130),(685.8,1147),(689.0,1163),(692.2,1176),(693.6,1188)]
cc=catmull(cpts,16); cy=cc[:,1]; cxv=cc[:,0]
def cx(y): return np.interp(y,cy,cxv)
kfit=np.polyfit([1090,1120,1150,1180],[711,704,698,694],2)
def kx(y): return np.polyval(kfit,y)
prof=out[1084:1092,686:709].mean(0)   # skin profile of lower belly
for y in range(1092,1192):
    c=cx(y); k=kx(y)
    for x in range(652,int(k)-1):
        d=x-c
        if d< -1.8: col=BG
        elif d<6.5:
            # rim region (line drawn later)
            t=np.clip((d-1.8)/4.7,0,1); 
            s0=prof[0]*(1-0.2*np.clip((y-1092)/94,0,1))
            col=RIM*(1-t**2)+s0*(t**2)
        else:
            u=np.clip((x-(c+6.5))/max(k-2-(c+6.5),1),0,1)
            col=prof[int(round(u*(len(prof)-1)))]*(1-0.2*np.clip((y-1092)/94,0,1))
        if y>=1186:  # blend into existing below
            f=(y-1186)/6.0; col=col*(1-f)+out[y,x]*f
        out[y,x]=col
# smooth the filled skin a little (inside only)
reg=np.zeros((H,W),np.float32)
for y in range(1092,1192):
    a=int(cx(y)+5); b=int(kx(y)-2)
    if b>a: reg[y,a:b]=1
bl=cv2.GaussianBlur(out,(0,0),1.6); out=blend(out,bl,feather(reg,1)*reg)
# redraw contour line, joining existing lines
w=np.r_[np.full(len(cc),3.3)]
lm=stroke(cc,3.3)
out=blend(out,INK,lm)
# keep crease line from original Gm (re-stamp where tuft hid it)
kk=np.array([(kx(y),y) for y in np.arange(1080,1182,1.0)])
kw=np.interp(kk[:,1],[1080,1100,1120,1182],[0.6,1.9,2.5,1.7])
km=stroke(kk,kw)*np.clip((yy-1078)/26.0,0.25,1.0)
out=blend(out,np.array([24,10,8],np.float32),km*0.95)
# clear spikes outside (x<contour-2) in rows 1095..1190 already set to BG; also rows 1085-1095 left of contour
for y in range(1080,1096):
    c=cx(y) if y>=1088 else 679
    for x in range(650,int(c-2.5)): 
        if lum(out[y:y+1,x:x+1])[0,0]<190 or True: out[y,x]=BG
save(out,'w/Gm2.png')
print('ok')
# ---- remove rim light along the interior crease line (right side), rows 1078..1185 ----
src=out.copy()
for y in range(1070,1196):
    k=kx(y)
    a0=int(np.floor(k+1.6)); b0=int(k+15)
    ref=src[y-2:y+3,b0:b0+3].reshape(-1,3).mean(0)
    for x in range(a0,b0):
        out[y,x]=ref
# soften the transition
reg=np.zeros((H,W),np.float32)
for y in range(1070,1196):
    k=kx(y)
    reg[y,int(k+1.5):int(k+14)]=1
bl=cv2.GaussianBlur(out,(0,0),1.2); out=blend(out,bl,cv2.GaussianBlur(reg,(0,0),1.0)*0.8)
# fade the thigh silhouette rim back in below the Y junction
for y in range(1178,1196):
    f=np.clip((y-1180)/12.0,0,1)
    out[y,686:712]=out[y,686:712]*(1-f)+G[y,686:712]*f
# re-stamp crease line crisp
out=blend(out,np.array([24,10,8],np.float32),km*0.95)
save(out,'w/Gm2.png'); print('rim removed')
# ---- hand: clean halo / smudge just outside the finger outlines ----
x0,y0,x1,y1=815,1140,985,1330
sub=out[y0:y1,x0:x1].copy(); Ls=lum(sub)
dark=(Ls<100).astype(np.uint8)
sealed=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
ff=np.where(sealed>0,0,255).astype(np.uint8)
outside=np.zeros_like(dark)
for seed in [(870-x0,1320-y0),(825-x0,1300-y0),(975-x0,1240-y0)]:
    f2=ff.copy(); m2=np.zeros((y1-y0+2,x1-x0+2),np.uint8)
    if ff[seed[1],seed[0]]==0: print('seed blocked',seed); continue
    cv2.floodFill(f2,m2,seed,128,flags=4)
    outside|=(f2==128).astype(np.uint8)
inside=(outside==0)
cv2.imwrite('w/hand_inside.png',inside.astype(np.uint8)*255)
sat=sub.max(-1)-sub.min(-1)
skinout=(~inside)&(sat>40)&(Ls>100)
dd=cv2.distanceTransform((~inside).astype(np.uint8)*0+ (inside==0).astype(np.uint8),cv2.DIST_L2,5)
yy2=np.arange(y0,y1)[:,None]+np.zeros((1,x1-x0)); xx2=np.arange(x0,x1)[None,:]+np.zeros((y1-y0,1))
zone=(~inside)&(dd<=13)&((yy2>1236)|(xx2<850))&(xx2<948)&(Ls>60)
far=(skinout&(dd>13)&(dd<32)).astype(np.float32)
num=cv2.GaussianBlur(sub*far[...,None],(0,0),9); den=cv2.GaussianBlur(far,(0,0),9)[...,None]
ref=num/np.maximum(den,1e-3)
w=np.clip((14-dd)/3.0,0,1)*zone
w=cv2.GaussianBlur(w.astype(np.float32),(0,0),0.7)*((~inside)&(xx2<950))
sub=sub*(1-w[...,None])+ref*w[...,None]
out[y0:y1,x0:x1]=sub
save(out,'w/Gm2.png'); print('hand cleaned')
# ---- remove stray dots the generator added on covered skin (chest, belly, hips, butt) ----
shirt=mask('shirt')>0.3; full=np.array(Image.open('m/shorts_full.png'))>127
reg=cv2.dilate((shirt|full).astype(np.uint8),np.ones((25,25),np.uint8)).astype(bool)
sk=skinness(out)>0.6
reg&=sk
out2,n=despeckle(out,reg,thr=12,maxarea=12,k=9)
print('specks removed px',n)
out=out2; save(out,'w/Gm2.png')

# ---- doubled breast front contour ----
out=undouble(out,584,646,648,700,gap=12,rimw=3.5)
save(out,'w/Gm2.png'); print('undouble done')
