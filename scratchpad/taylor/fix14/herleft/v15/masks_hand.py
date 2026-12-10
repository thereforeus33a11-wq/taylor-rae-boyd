from common import *
def outside_flood(img, bx, thr=100, top_excl=None, extra_block=None):
    x0,y0,x1,y1=bx
    L=lum(img)[y0:y1,x0:x1]
    free=(L>=thr)
    if extra_block is not None: free&=~extra_block[y0:y1,x0:x1]
    free=free.astype(np.uint8)
    n,lab=cv2.connectedComponents(free,connectivity=4)
    h,w=free.shape
    border=set()
    for (yy_,xx_) in [(0,slice(None)),(h-1,slice(None))]:
        pass
    lab_top=lab[0]; lab_bot=lab[-1]; lab_l=lab[:,0]; lab_r=lab[:,-1]
    ids=set(np.unique(np.concatenate([lab_bot,lab_l,lab_r])))
    xs=np.arange(x0,x1)
    for i,x in enumerate(xs):
        if top_excl and top_excl[0]<=x<=top_excl[1]: continue
        ids.add(lab_top[i])
    ids.discard(0)
    out=np.zeros((H,W),bool); out[y0:y1,x0:x1]=np.isin(lab,list(ids))&(free>0)
    return out
if __name__=='__main__':
    HRb=loadm(HRD+'bare_clean_v14a.png'); HRc=loadm(HRD+'clothed_clean_v14a.png')
    bx=(812,1030,970,1314)
    # forearm top: find outline xs at y=1030
    L=lum(HRb); r=np.nonzero(L[1030,812:970]<100)[0]+812; print('ink at top row',r)
    out=outside_flood(HRb,bx,top_excl=(r.min(),r.max()))
    sil=box(*bx)&~out
    save(np.stack([sil*255]*3,-1).astype(np.float32),'w/sil_b.png')
    np.save('w/sil_b.npy',sil)
    # clothed: red glove + finger skin + outline; denim etc blocked by treating saturated blue as free outside
    Lc=lum(HRc); rc=np.nonzero(Lc[1030,812:970]<100)[0]+812; print('clothed ink top row',rc)
    outc=outside_flood(HRc,bx,top_excl=(rc.min(),rc.max()))
    silc=box(*bx)&~outc
    save(np.stack([silc*255]*3,-1).astype(np.float32),'w/sil_c.png')
    np.save('w/sil_c.npy',silc)
