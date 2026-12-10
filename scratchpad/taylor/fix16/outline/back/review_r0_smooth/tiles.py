import sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B=SCR+'/fix16/outline/back/'
OUT=B+'review_r0_smooth/sheets/'
T=110; S=4; STEP=90
def fig_mask(a):
    bg=np.array([203,202,202])
    d=np.abs(a.astype(int)-bg).max(2)>10
    d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    big=1+np.argmax(st[1:,4])
    return (lab==big).astype(np.uint8)
def tiles_for(a):
    m=fig_mask(a)
    cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    centers=[]
    for c in cs:
        c=c[:,0,:]
        if len(c)<150: continue
        for i in range(0,len(c),STEP):
            x,y=c[i]
            if all((x-cx)**2+(y-cy)**2>55**2 for cx,cy in centers):
                centers.append((int(x),int(y)))
    return centers
def crop(a,cx,cy):
    x0=max(0,min(a.shape[1]-T,cx-T//2)); y0=max(0,min(a.shape[0]-T,cy-T//2))
    c=Image.fromarray(a[y0:y0+T,x0:x0+T]).resize((T*S,T*S),Image.LANCZOS)
    d=ImageDraw.Draw(c)
    for k in range(0,T,10):
        xx=(( (x0+k)//10*10)-x0)
        L=10 if ((x0+xx)%50==0) else 5
        d.line([(xx*S,0),(xx*S,L)],fill=(255,0,255)); d.line([(xx*S,T*S-1),(xx*S,T*S-1-L)],fill=(255,0,255))
        yy=(((y0+k)//10*10)-y0)
        L=10 if ((y0+yy)%50==0) else 5
        d.line([(0,yy*S),(L,yy*S)],fill=(255,0,255)); d.line([(T*S-1,yy*S),(T*S-1-L,yy*S)],fill=(255,0,255))
    return c,(x0,y0)
def sheet(a,centers,name,per=8,cols=4):
    files=[]
    for si in range(0,len(centers),per):
        grp=centers[si:si+per]
        rows=(len(grp)+cols-1)//cols
        W=cols*(T*S+6); H=rows*(T*S+22)
        sh=Image.new('RGB',(W,H),(40,40,40)); d=ImageDraw.Draw(sh)
        for j,(cx,cy) in enumerate(grp):
            c,(x0,y0)=crop(a,cx,cy)
            px=(j%cols)*(T*S+6); py=(j//cols)*(T*S+22)
            sh.paste(c,(px,py+20))
            d.text((px+4,py+4),f'#{si+j} x{x0}-{x0+T} y{y0}-{y0+T}',fill=(255,255,0))
        f=OUT+f'{name}_{si//per:02d}.png'; sh.save(f); files.append(f)
    return files
if __name__=='__main__':
    kind=sys.argv[1]
    a=np.array(Image.open(B+kind+'_v16outline.png').convert('RGB'))
    cs=tiles_for(a)
    cs.sort(key=lambda p:(p[1]//200,p[0]))
    json.dump(cs,open(OUT+kind+'_centers.json','w'))
    print(len(cs)); print(sheet(a,cs,kind+'_sil'))
