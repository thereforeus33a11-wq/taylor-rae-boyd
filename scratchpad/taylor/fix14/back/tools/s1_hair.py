from common14 import *
C=load('c13'); B=load('b13'); V=load('c12'); VB=load('b12')
same=np.abs(C-B).max(2)<2
greyish=(sat(C)<22)&(lum(C)>150)&(lum(C)<240)
bluish=(C[...,2]>C[...,0]+3)&(lum(C)>150)
d=np.abs(V-C).max(2)
v12hair=(sat(V)>14)|(lum(V)>232)
boxes=[(684,600,792,700),(934,585,970,632),(950,338,990,455),(994,588,1016,666)]
M=np.zeros((H,W),bool)
for (x0,y0,x1,y1) in boxes:
    bm=box(x0,y0,x1,y1)
    M|=bm&(greyish|bluish)&(d>10)&v12hair
M=dil(M,2)
seam=box(984,609,1012,616)|poly([(986,616),(992,616),(1000,670),(994,670)])
M&=~seam
w=feather(M,0.8)*(~seam)
C[:]=blend(C,V,w)
B[:]=blend(B,V,w*same)
np.save(ST+'/m_s1.npy',M)
stage_save('s1',C,B)
print(M.sum())
# pass 2: desaturated leftovers in the central holes, and pure-bg pixels at the hair/arm junction
V=load('c12')
M2=np.zeros((H,W),bool)
for (x0,y0,x1,y1) in [(684,600,792,700),(934,585,970,632)]:
    M2|=box(x0,y0,x1,y1)&(sat(C)<sat(V)-10)&(np.abs(V-C).max(2)>6)&v12hair
M2=dil(M2,1)
w2=feather(M2,0.6)
C[:]=blend(C,V,w2); B[:]=blend(B,V,w2*same)
def inpaint_box(img,mask,r=3):
    u8=np.clip(img,0,255).astype(np.uint8)
    out=cv2.inpaint(u8,mask.astype(np.uint8),r,cv2.INPAINT_TELEA).astype(np.float32)
    return out
J=box(1000,600,1020,668)&(sat(C)<5)&(np.abs(lum(C)-202.5)<5)
J=dil(J,1)&box(1000,600,1020,668)&(lum(C)>100)
for img in (C,B):
    img[:]=np.where(J[...,None],inpaint_box(img,J),img)
stage_save('s1',C,B)
print('pass2',M2.sum(),J.sum())
