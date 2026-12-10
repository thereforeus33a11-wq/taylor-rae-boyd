import sys, numpy as np, cv2
from PIL import Image
img=np.array(Image.open(sys.argv[1]).convert('RGB'))
m=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/front/measure/allowed_mask.png').convert('L'))>127
ref=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/clothed_v14.png').convert('RGB'))
out=img.copy()
diff=(np.abs(img.astype(int)-ref.astype(int)).sum(2)>0)&~m
out[diff]=[255,0,255]
edge=m ^ cv2.erode(m.astype(np.uint8),np.ones((3,3))).astype(bool)
out[edge]=[0,160,255]
x0,y0,x1,y1=[int(v) for v in sys.argv[3:7]]; s=int(sys.argv[7])
c=out[y0:y1,x0:x1]
Image.fromarray(c).resize(((x1-x0)*s,(y1-y0)*s),Image.NEAREST).save(sys.argv[2])
