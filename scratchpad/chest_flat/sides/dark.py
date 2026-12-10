from PIL import Image
import numpy as np, sys
tag=sys.argv[1]
for n,box in [('hisleft',(600,540,1000,900)),('hisright',(660,520,1060,880))]:
    a=np.asarray(Image.open('%s_%s.png'%(n,tag)).crop(box)).astype(float)
    b=np.clip((a-12)*255/55,0,255).astype(np.uint8)
    Image.fromarray(b).resize((800,720),Image.LANCZOS).save('dark_%s_%s.png'%(n,tag))
