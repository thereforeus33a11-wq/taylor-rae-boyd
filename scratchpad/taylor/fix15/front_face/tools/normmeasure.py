import sys, glob, cv2, numpy as np
sys.path.insert(0,'tools')
from measure import measure
from PIL import Image
exec(open('tools/facecrop.py').read().split("out,tile,cols")[0])
rows=[]
for f in sys.argv[1:]:
    im=np.asarray(Image.open(f).convert('RGB'))
    L,R=irises(im); mid=(L+R)/2; ipd=np.hypot(*(R-L)); s=104.0/ipd
    M=np.float32([[s,0,400-s*mid[0]],[0,s,272-s*mid[1]]])
    w=cv2.warpAffine(im,M,(800,800),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    n='norm/'+f.split('/')[-1]; Image.fromarray(w).save(n)
    r=measure(n)
    try:
        mo=r['mouth']; ch=r['chin']; g=r['gaze(lw,rw,off)']
        print(f.split('/')[-1][:38].ljust(38),'ang %5.2f mouthdx %5.1f chindx %5.1f chiny %4d sym %.3f irisA %d/%d dy %.1f gaze %s'%(r['eye_angle'],(mo[0]-400) if mo else 99,ch[0]-400 if ch else 99,ch[1] if ch else 0,r['sym'],r['irisL'][2],r['irisR'][2],r['irisR'][1]-r['irisL'][1],[x[:2] for x in g]))
    except Exception as e: print(f, r, e)
