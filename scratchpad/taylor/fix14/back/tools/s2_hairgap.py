from common14 import *
C,B=stage_load('s1')
for img in (C,B):
    reg=box(1000,640,1045,800)
    ink=(lum(img)<120)&reg
    n,lab=cv2.connectedComponents(ink.astype(np.uint8),connectivity=8)
    # arm line component: the one containing the dark pixel nearest (1031,760)
    ys,xs=np.nonzero(ink); k=np.argmin((xs-1031)**2+(ys-760)**2); arm=lab==lab[ys[k],xs[k]]
    dist=cv2.distanceTransform((~arm).astype(np.uint8),cv2.DIST_L2,3)
    # left of the arm line: for each row, min x of arm
    left=np.zeros((H,W),bool)
    for y in range(640,800):
        xa=np.nonzero(arm[y])[0]
        if len(xa): left[y,:xa.min()]=True
    G=isbg(img,8)&reg&left&(dist<=5.5)
    img[G]=np.array([250,243,228],np.float32)
    print(G.sum())
stage_save('s2',C,B)
for img in (C,B):
    g=olive(img); g[900:]=False
    img[:]=neighbor_fill(img,g,r=1)
    print('olive',g.sum(),olive(img)[:900].sum())
stage_save('s2',C,B)
