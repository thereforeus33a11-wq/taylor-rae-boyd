from common import *
def apply_freckles(img,P,LR=None):
    if LR is None: LR=np.load(WORK+'/frk_LR.npy').astype(np.float32)
    s=0.5+0.5*np.clip(P,0,1)
    # only on skin pixels
    R,G,B=img[...,0],img[...,1],img[...,2]; rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3)
    sk=np.clip((rb-25)/20,0,1)*np.clip((ratio-0.4)/0.12,0,1)*np.clip((img.mean(2)-80)/40,0,1)
    return img*np.exp(LR*(s*sk)[...,None])
