import cv2, numpy as np
X0,Y0,X1,Y1=680,640,1010,830   # work box
def prmask(I):
    B,G,R=[I[...,i].astype(np.float32) for i in range(3)]
    L=(B+G+R)/3
    m=(L>45)&((R-B)<22)&((R-G)<22)
    box=np.zeros_like(m); box[660-Y0:805-Y0, 718-X0:980-X0]=True
    import sys; sys.path.insert(0,'.')
    from build_mask import mask as _pm
    inside=_pm(0)[Y0:Y1,X0:X1]>0.5
    inside=cv2.erode(inside.astype(np.uint8),np.ones((9,9),np.uint8))>0
    return m&box&inside
def fabric(I,m):
    md=cv2.dilate(m.astype(np.uint8),np.ones((7,7),np.uint8))
    F=cv2.inpaint(I,md,9,cv2.INPAINT_TELEA)
    return F,md
def run(Opath,Vpath,out_prefix,flow_sigma=18):
    O=cv2.imread(Opath)[Y0:Y1,X0:X1]; V=cv2.imread(Vpath)[Y0:Y1,X0:X1]
    mo=prmask(O); mv=prmask(V)
    Fo,mdo=fabric(O,mo); Fv,mdv=fabric(V,mv)
    Lo=O.astype(np.float32).mean(2); Lfo=Fo.astype(np.float32).mean(2)
    a=np.clip((Lo-Lfo)/np.maximum(130.0-Lfo,20.0),0,1)*(mdo>0)
    # flow from V-print to O-print
    def pm(I,F,md):
        d=np.clip(I.astype(np.float32).mean(2)-F.astype(np.float32).mean(2),0,None)*(md>0)
        return np.clip(d*2.5,0,255).astype(np.uint8)
    pv=pm(V,Fv,mdv); po=pm(O,Fo,mdo)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
    dis.setFinestScale(0); dis.setPatchSize(16); dis.setPatchStride(4); dis.setGradientDescentIterations(50)
    dis.setVariationalRefinementIterations(10)
    flow=dis.calc(pv,po,None)
    w=cv2.GaussianBlur((pv>20).astype(np.float32),(0,0),3)+1e-3
    fs=np.stack([cv2.GaussianBlur(flow[...,i]*w,(0,0),flow_sigma)/cv2.GaussianBlur(w,(0,0),flow_sigma) for i in range(2)],2)
    h,wd=pv.shape; gx,gy=np.meshgrid(np.arange(wd,dtype=np.float32),np.arange(h,dtype=np.float32))
    mx=gx+fs[...,0]; my=gy+fs[...,1]
    Ow=cv2.remap(O.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    Fow=cv2.remap(Fo.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    aw=cv2.remap(a.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    mdw=cv2.remap((mdo>0).astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    New=Ow+(1-aw[...,None])*(Fv.astype(np.float32)-Fow)
    # outside the (warped) dilated print area use Fv exactly
    k=np.clip(cv2.GaussianBlur(mdw,(0,0),1.0)*1.5,0,1)[...,None]
    New=Fv.astype(np.float32)*(1-k)+New*k
    np.save(out_prefix+'_flow.npy',fs)
    cv2.imwrite(out_prefix+'_Fv.png',Fv); cv2.imwrite(out_prefix+'_Fo.png',Fo); cv2.imwrite(out_prefix+'_new.png',np.clip(np.round(New),0,255).astype(np.uint8))
    cv2.imwrite(out_prefix+'_pv.png',pv); cv2.imwrite(out_prefix+'_po.png',po)
    pw=cv2.remap(po,mx,my,cv2.INTER_LINEAR)
    cv2.imwrite(out_prefix+'_overlay_before.png',np.stack([np.zeros_like(pv),pv,po],2))
    cv2.imwrite(out_prefix+'_overlay_after.png',np.stack([np.zeros_like(pv),pv,pw],2))
    mag=np.hypot(fs[...,0],fs[...,1])*(pv>20)
    print('flow over print: max %.2f mean %.2f px; dx range %.1f..%.1f dy range %.1f..%.1f'%(mag.max(),mag[pv>20].mean(),fs[...,0][pv>20].min(),fs[...,0][pv>20].max(),fs[...,1][pv>20].min(),fs[...,1][pv>20].max()))
    return New
if __name__=='__main__':
    import sys
    run('orig_front.png',sys.argv[1],sys.argv[2])
