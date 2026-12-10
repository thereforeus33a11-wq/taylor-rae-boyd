from PIL import Image
import numpy as np
fs=['v3/FRONT_N21.png','v2/n21left__krea-3-edit__0.png','v2/n21left__flux-3-image-edit__0.png','v2/n21left__nano-banana-2-1-edit__0.png','v2/n21right__nano-banana-2-1-edit__1.png','v2/n21right__flux-3-image-edit__0.png','v2/n21right__nano-banana-2-1-edit__2.png','v2/n21back__flux-3-image-edit__0.png','v2/n21back__nano-banana-pro-edit__0.png','v2/n21back__nano-banana-2-1-edit__1.png']
for f in fs:
  a=np.asarray(Image.open(f).convert('RGB')).astype(int)
  R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]
  bg=np.median(a[:20].reshape(-1,3),axis=0)
  fg=np.abs(a-bg).sum(2)>45
  rows=fg.sum(1)
  # head top: first row with >=40 fg px
  ht=np.argmax(rows>=40)
  den=(B>R+30)&(B>110)&(R<150)&(G<150)
  den[:900]=False
  dr=np.where(den.sum(1)>25)[0]
  # skin rows
  skin=(R>180)&(R-B>50)&(G>110)&(G<190)
  # hair pale: R>220,G>200,B>150 and R-B<80
  hair=(R>215)&(G>195)&(B>140)&(B<215)&(R-B>25)
  hr=np.where(hair.sum(1)>15)[0]
  # flip flop: dark plum
  ff=(R<120)&(R>50)&(G<60)&(B<70)&(R>B)
  ff[:2200]=False
  fr=np.where(ff.sum(1)>10)[0]
  # skin colour median in thigh region rows between denim bottom+100 and +300
  db=dr.max() if len(dr) else 0
  sk=a[db+120:db+320][skin[db+120:db+320]]
  den_med=np.median(a[den],axis=0)
  print(f.split('/')[-1][:32].ljust(33),'bg',bg.astype(int),'headtop',ht,'hair y',hr.min(),hr.max(),'denim',dr.min(),db,'sole',fr.min() if len(fr) else -1,fr.max() if len(fr) else -1,'skin',np.median(sk,axis=0).astype(int),'denim',den_med.astype(int))
