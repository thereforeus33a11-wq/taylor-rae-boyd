from common import *
Q=load('Q_dh.png')
bq=np.array(Image.open('Q_bg.png'))>0
bgA=bgimg()
# replace Q bg by A's bg, keep AA (dehalo already re-rendered AA over Q's own bg fit)
Qbg=np.load('Q_dh.png.bg.npy')
Q=Q+(bgA-Qbg)*(1-np.clip((Qbg.mean(2)-Q.mean(2))/(Qbg.mean(2)-30),0,1))[...,None]
# colour map skin
M=np.load('qcolM.npy')
X=np.concatenate([Q,np.ones(Q.shape[:2]+(1,),np.float32)],-1)
Qm=X@M
R,G,B=Q[...,0],Q[...,1],Q[...,2]; rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3)
w=np.clip((rb-25)/25,0,1)*np.clip((ratio-0.45)/0.15,0,1)*np.clip((Q.mean(2)-50)/40,0,1)
w=cv2.GaussianBlur(w,(0,0),0.7)
Qc=Q*(1-w[...,None])+Qm*w[...,None]
# mild unsharp on luminance to counter upscale softness
bl=cv2.GaussianBlur(Qc,(0,0),1.0)
Qc=Qc+0.45*(Qc-bl)
save(Qc,'Qc.png')
np.save('Qc_skinw.npy',w.astype(np.float16))
