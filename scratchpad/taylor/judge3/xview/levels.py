from PIL import Image
import numpy as np, sys
def clusters(ys,gap=6):
  out=[]; 
  for y in ys:
    if out and y-out[-1][1]<=gap: out[-1][1]=y
    else: out.append([y,y])
  return out
for f in sys.argv[1:]:
  a=np.asarray(Image.open(f).convert('RGB')).astype(int)
  R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]
  red=(R>140)&(G<90)&(B<90)&(R-G>80)
  ys=np.where(red.sum(1)>4)[0]
  cl=clusters(ys)
  # pale cuff: whitish blue R 180-235, B>R+5
  cuff=(R>170)&(R<240)&(B>R+8)&(G>170)
  cuff[:1000]=False
  cy=np.where(cuff.sum(1)>15)[0]
  # skin rows lowest above sole: soles
  print(f.split('/')[-1][:30].ljust(31),'red clusters',[tuple(c) for c in cl if c[1]-c[0]>2],'cuff',(cy.min(),cy.max()) if len(cy) else None)
