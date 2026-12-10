import numpy as np, cv2
def fill_flow(flow, valid, scales=(4,8,16,32,64,128)):
    """fill flow where ~valid by multi-scale normalized convolution"""
    out=np.where(valid[...,None],flow,0).astype(np.float32); v=valid.astype(np.float32)
    acc=np.zeros_like(flow); w=np.zeros(valid.shape,np.float32)
    filled=valid.copy()
    for s in scales:
        num=np.dstack([cv2.GaussianBlur(flow[...,i]*v,(0,0),s) for i in range(2)])
        den=cv2.GaussianBlur(v,(0,0),s)
        est=num/np.maximum(den,1e-6)[...,None]
        take=(~filled)&(den>0.05)
        out[take]=est[take]; filled|=take
    out[~filled]=0
    return out
def local_align(C, G, exclude, maxmag=10, smooth=6):
    """C,G float RGB same size; exclude: bool mask where content differs (garments). returns G warped to C."""
    cg=cv2.cvtColor(C.astype(np.uint8),cv2.COLOR_RGB2GRAY); gg=cv2.cvtColor(G.astype(np.uint8),cv2.COLOR_RGB2GRAY)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    flow=dis.calc(cg,gg,None)  # C(x) ~ G(x+flow)
    # validity: textured, not excluded
    gx=cv2.Sobel(cg,cv2.CV_32F,1,0); gy=cv2.Sobel(cg,cv2.CV_32F,0,1)
    tex=cv2.GaussianBlur(np.hypot(gx,gy),(0,0),3)>12
    valid=tex&(~exclude)&(np.hypot(flow[...,0],flow[...,1])<maxmag)
    f=fill_flow(flow,valid)
    f=np.dstack([cv2.GaussianBlur(f[...,i],(0,0),smooth) for i in range(2)])
    H,W=cg.shape
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    Ga=cv2.remap(G.astype(np.float32),X+f[...,0],Y+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return Ga,f
