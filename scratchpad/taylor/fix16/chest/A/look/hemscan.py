import sys; from PIL import Image; import numpy as np
c=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
L=c[...,0]*.299+c[...,1]*.587+c[...,2]*.114
red=(c[...,0]>100)&(c[...,1]<90)&(c[...,2]<90)&(c[...,0]-c[...,1]>50)
xs=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else list(range(640,805,5))
for x in xs:
  col=red[585:665,x]; ys=np.where(col)[0]+585
  if not len(ys): print(x,'none'); continue
  r0,r1=ys.min(),ys.max()
  # top edge: scan up from r0 until L>128 (shirt)
  y=r0
  while L[y,x]<128: y-=1
  a,b=L[y,x],L[y+1,x]; ts=y+(a-128)/(a-b)
  y=r1
  while L[y,x]<128: y+=1
  a,b=L[y-1,x],L[y,x]; bs=y-1+(128-a)/(b-a)
  g=c[y:y+25,x,1]; dg=g[:-1]-g[1:]; k=int(np.argmax(dg))
  print(x,'red %d-%d'%(r0,r1),'top %.1f'%ts,'bot %.1f'%bs,'band %.1f'%(bs-ts),'tan@%d (dG %d) strip %d'%(y+k+1,dg[k],y+k+1-bs))
