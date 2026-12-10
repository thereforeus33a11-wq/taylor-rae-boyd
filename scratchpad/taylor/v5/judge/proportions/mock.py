from PIL import Image; import numpy as np
c=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/FRONT_v5.png').convert('RGB'))
H,W,_=c.shape
bg=np.array([201,201,201],np.uint8)
out=c.copy()
# 1) remove sidewall on image-right flip-flop above strap
out[2268:2345,1098:1120]=bg
# 2) shear image-right leg
y0,y1,D=1210,2240,100
for y in range(y0,H):
  dx=int(round(D*min(1,(y-y0)/(y1-y0))))
  if dx==0: continue
  # gap x: midpoint between legs
  t=(y-1250)/(2200-1250); gx=int(798+ (850-798)*min(max(t,0),1))
  xr=1100 if y<1295 else 1140
  seg=out[y,gx:xr].copy()
  out[y,gx:xr]=bg
  out[y,gx-dx:xr-dx]=np.where((np.abs(seg.astype(int)-bg).sum(1)<12)[:,None], out[y,gx-dx:xr-dx], seg)
# 3) compress feet
a=2250; top=Image.fromarray(out)
feet=top.crop((0,a,W,2510)); nh=int(round((2510-a)*0.65))
feet=feet.resize((W,nh),Image.LANCZOS)
o2=np.array(top); o2[a:2510]=bg; o2[a:a+nh]=np.array(feet)
Image.fromarray(o2).save('mock_fix.png')
Image.fromarray(o2).crop((300,1100,1400,2528)).resize((550,714)).save('mock_legs_small.png')
Image.fromarray(o2).resize((848,1264)).save('mock_full_small.png')
