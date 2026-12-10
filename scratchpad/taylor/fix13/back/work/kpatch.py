from common import *
def class_weights(a):
    R,G,B=a[...,0],a[...,1],a[...,2]; rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3)
    l=a.mean(2)
    wsk=np.clip((rb-35)/20,0,1)*np.clip((ratio-0.5)/0.12,0,1)*np.clip((l-60)/30,0,1)
    whr=np.clip((rb-20)/15,0,1)*np.clip((0.52-ratio)/0.1,0,1)*np.clip((l-90)/30,0,1)
    return wsk,whr
def map_kling(K,bgA):
    Mh=np.load('kcol_hair.npy'); Ms=np.load('kcol_skin.npy')
    X=np.concatenate([K,np.ones(K.shape[:2]+(1,),np.float32)],-1)
    Kh=X@Mh; Ks=X@Ms
    wsk,whr=class_weights(K)
    out=K*(1-wsk-whr)[...,None]+Ks*wsk[...,None]+Kh*whr[...,None]
    # bg: replace kling bg with A's fitted bg
    bk=bgmask(K)
    out[bk]=bgA[bk]
    return out
