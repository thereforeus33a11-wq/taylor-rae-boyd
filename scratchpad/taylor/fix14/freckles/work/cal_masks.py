import sys, numpy as np, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
AREAS={
 'dbcb_L':('dbcb6747-image.png',[(235,120),(300,100),(420,100),(500,125),(540,170),(575,250),(600,330),(600,400),(560,370),(500,300),(420,272),(300,268),(235,255)]),
 'dbcb_R':('dbcb6747-image.png',[(630,360),(700,300),(790,190),(860,150),(920,140),(960,170),(975,260),(940,295),(850,305),(760,345),(680,385)]),
 '3401':('3401617f-image.png',[(410,260),(470,250),(540,255),(600,280),(650,340),(670,420),(660,520),(640,600),(600,640),(520,640),(450,600),(400,520),(390,400),(395,300)]),
 'eb06_L':('eb06e4b5-image.png',[(130,330),(170,280),(230,250),(330,240),(400,250),(330,330),(250,380),(170,420),(130,420)]),
 'eb06_R':('eb06e4b5-image.png',[(610,290),(640,240),(700,215),(770,215),(800,250),(780,300),(720,320),(650,330)]),
}
def masks(name):
    f,poly=AREAS[name]
    img=F.load_rgb(U+f)
    reg=F.poly_mask(img.shape,poly)
    skin=F.skin_mask(img)
    a=img.astype(np.float32)
    cl=np.dstack([cv2.morphologyEx(a[...,c],cv2.MORPH_CLOSE,F.disk(7)) for c in range(3)])
    gr=cl[...,1]/np.maximum(cl[...,0],1)
    L=F.lum(cl)
    hi=(L>222)
    reg_skin=reg & skin & ~hi
    pale=reg_skin & (gr>=0.745)
    tan=reg_skin & (gr<0.745)
    return img,reg_skin,pale,tan
if __name__=='__main__':
    for n in AREAS:
        img,rs,pale,tan=masks(n)
        ov=img.astype(np.float32).copy()
        ov[pale]=ov[pale]*0.6+np.array([0,255,0])*0.4
        ov[tan]=ov[tan]*0.6+np.array([255,0,255])*0.4
        ys,xs=np.nonzero(rs); 
        F.save_rgb(ov[max(0,ys.min()-20):ys.max()+20, max(0,xs.min()-20):xs.max()+20],'work/calmask_'+n+'.png')
        print(n,'pale px',pale.sum(),'tan px',tan.sum())
